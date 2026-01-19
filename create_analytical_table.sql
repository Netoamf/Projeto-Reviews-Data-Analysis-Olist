-- ============================================================================
-- SQL Data Modeling Pipeline: Reviews e Recompra
-- ============================================================================
-- Dataset: Olist E-commerce
-- Objective: Create analytical table combining customer reviews with repurchase behavior
-- Database: SQLite
-- ============================================================================

-- ============================================================================
-- ETAPA 1: Identificação de Clientes Únicos
-- ============================================================================
-- Goal: Ensure each customer has a unique, consistent identifier
-- Strategy: Use customer_unique_id as the primary identifier since customer_id
--          can have multiple values for the same customer across different orders
-- ============================================================================

DROP TABLE IF EXISTS dim_customers;

CREATE TABLE dim_customers AS
SELECT DISTINCT
    customer_unique_id,
    customer_id,
    customer_zip_code_prefix,
    customer_city,
    customer_state
FROM stg_customers
ORDER BY customer_unique_id;

-- Validation: Check for duplicates
SELECT 
    'dim_customers' as table_name,
    COUNT(*) as total_rows,
    COUNT(DISTINCT customer_unique_id) as unique_customers
FROM dim_customers;

-- ============================================================================
-- ETAPA 2: Cálculo do Histórico de Compras por Cliente
-- ============================================================================
-- Goal: Calculate purchase metrics for each customer
-- Metrics: total orders, first order date, last order date
-- Filter: Only consider delivered orders for accurate purchase history
-- ============================================================================

DROP TABLE IF EXISTS customer_purchase_history;

CREATE TABLE customer_purchase_history AS
SELECT 
    c.customer_unique_id,
    COUNT(o.order_id) as total_orders,
    MIN(o.order_purchase_timestamp) as first_order_date,
    MAX(o.order_purchase_timestamp) as last_order_date
FROM dim_customers c
INNER JOIN stg_orders o 
    ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'  -- Only count completed orders
GROUP BY c.customer_unique_id;

-- Validation: Check purchase history distribution
SELECT 
    'Purchase History Summary' as metric,
    COUNT(*) as customers_with_orders,
    MIN(total_orders) as min_orders,
    MAX(total_orders) as max_orders,
    ROUND(AVG(total_orders), 2) as avg_orders
FROM customer_purchase_history;

-- ============================================================================
-- ETAPA 3: Definição da Variável de Recompra
-- ============================================================================
-- Goal: Create binary repurchase flag
-- Business Rule: 2+ orders = repurchased (1), 1 order = not repurchased (0)
-- ============================================================================

DROP TABLE IF EXISTS customer_repurchase;

CREATE TABLE customer_repurchase AS
SELECT 
    customer_unique_id,
    total_orders,
    first_order_date,
    last_order_date,
    CASE 
        WHEN total_orders >= 2 THEN 1 
        ELSE 0 
    END as repurchased
FROM customer_purchase_history;

-- Validation: Check repurchase distribution
SELECT 
    'Repurchase Distribution' as metric,
    repurchased,
    COUNT(*) as customer_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) as percentage
FROM customer_repurchase
GROUP BY repurchased;

-- ============================================================================
-- ETAPA 4: Associação dos Reviews aos Clientes
-- ============================================================================
-- Goal: Link reviews to customers and select first review per customer
-- Strategy: 
--   1. Join reviews -> orders -> customers
--   2. Filter for non-null review text
--   3. Select first review per customer (by creation date)
-- Rationale: Avoid temporal leakage and maintain independence
-- ============================================================================

DROP TABLE IF EXISTS customer_reviews;

CREATE TABLE customer_reviews AS
WITH reviews_with_customer AS (
    SELECT 
        c.customer_unique_id,
        r.review_id,
        r.review_score,
        r.review_comment_title,
        r.review_comment_message,
        r.review_creation_date,
        r.review_answer_timestamp,
        o.order_purchase_timestamp,
        -- Rank reviews by creation date (earliest first)
        ROW_NUMBER() OVER (
            PARTITION BY c.customer_unique_id 
            ORDER BY r.review_creation_date ASC
        ) as review_rank
    FROM stg_order_reviews r
    INNER JOIN stg_orders o 
        ON r.order_id = o.order_id
    INNER JOIN dim_customers c 
        ON o.customer_id = c.customer_id
    WHERE 
        -- Only include reviews with actual text content
        r.review_comment_message IS NOT NULL 
        AND TRIM(r.review_comment_message) != ''
        -- Only delivered orders
        AND o.order_status = 'delivered'
)
SELECT 
    customer_unique_id,
    review_id,
    review_score,
    review_comment_title,
    review_comment_message as review_text,
    review_creation_date as review_date,
    order_purchase_timestamp
FROM reviews_with_customer
WHERE review_rank = 1  -- Only first review per customer
ORDER BY customer_unique_id;

-- Validation: Check review association
SELECT 
    'Review Association Summary' as metric,
    COUNT(*) as customers_with_reviews,
    COUNT(DISTINCT customer_unique_id) as unique_customers,
    MIN(LENGTH(review_text)) as min_review_length,
    MAX(LENGTH(review_text)) as max_review_length,
    ROUND(AVG(LENGTH(review_text)), 2) as avg_review_length,
    ROUND(AVG(review_score), 2) as avg_review_score
FROM customer_reviews;

-- ============================================================================
-- ETAPA 5: Construção da Tabela Analítica Final
-- ============================================================================
-- Goal: Combine all components into final analytical table
-- Structure: One row per customer with review + repurchase behavior
-- Note: Only customers with reviews are included
-- ============================================================================

DROP TABLE IF EXISTS customer_reviews_repurchase;

CREATE TABLE customer_reviews_repurchase AS
SELECT 
    cr.customer_unique_id,
    cr.review_text,
    cr.review_score,
    cr.review_date,
    COALESCE(crp.total_orders, 1) as total_orders,  -- Default to 1 if missing
    COALESCE(crp.repurchased, 0) as repurchased     -- Default to 0 if missing
FROM customer_reviews cr
LEFT JOIN customer_repurchase crp 
    ON cr.customer_unique_id = crp.customer_unique_id
ORDER BY cr.customer_unique_id;

-- ============================================================================
-- VALIDATION QUERIES
-- ============================================================================

-- Test 1: Verify one review per customer
SELECT 
    'Test 1: Multiple Reviews Per Customer' as test_name,
    COUNT(*) as violations_found,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END as status
FROM (
    SELECT customer_unique_id, COUNT(*) as cnt
    FROM customer_reviews_repurchase
    GROUP BY customer_unique_id
    HAVING cnt > 1
);

-- Test 2: Verify repurchase logic
SELECT 
    'Test 2: Repurchase Logic Consistency' as test_name,
    COUNT(*) as violations_found,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END as status
FROM customer_reviews_repurchase
WHERE (total_orders >= 2 AND repurchased = 0)
   OR (total_orders = 1 AND repurchased = 1);

-- Test 3: Check for null values in key fields
SELECT 
    'Test 3: Null Values in Key Fields' as test_name,
    COUNT(*) as violations_found,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END as status
FROM customer_reviews_repurchase
WHERE customer_unique_id IS NULL
   OR review_text IS NULL
   OR review_score IS NULL
   OR total_orders IS NULL
   OR repurchased IS NULL;

-- Test 4: Verify review text is not empty
SELECT 
    'Test 4: Empty Review Text' as test_name,
    COUNT(*) as violations_found,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END as status
FROM customer_reviews_repurchase
WHERE TRIM(review_text) = '';

-- Final Summary Statistics
SELECT 
    '=== FINAL TABLE SUMMARY ===' as summary,
    COUNT(*) as total_customers,
    SUM(repurchased) as repurchased_customers,
    COUNT(*) - SUM(repurchased) as non_repurchased_customers,
    ROUND(AVG(repurchased) * 100, 2) as repurchase_rate_pct,
    ROUND(AVG(total_orders), 2) as avg_orders_per_customer,
    ROUND(AVG(review_score), 2) as avg_review_score,
    MIN(LENGTH(review_text)) as min_review_length,
    MAX(LENGTH(review_text)) as max_review_length,
    ROUND(AVG(LENGTH(review_text)), 2) as avg_review_length
FROM customer_reviews_repurchase;

-- Distribution of repurchase by review score
SELECT 
    review_score,
    COUNT(*) as customer_count,
    SUM(repurchased) as repurchased_count,
    ROUND(AVG(repurchased) * 100, 2) as repurchase_rate_pct
FROM customer_reviews_repurchase
GROUP BY review_score
ORDER BY review_score;

-- ============================================================================
-- END OF PIPELINE
-- ============================================================================
