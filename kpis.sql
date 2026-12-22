-- 1. Open AP/AR Aging summary (dummy retail data)
SELECT
    type,
    aging_bucket,
    COUNT(*) AS invoice_count,
    ROUND(SUM(amount_brl), 2) AS total_open_brl
FROM invoices_ap_ar
WHERE paid_flag = 0
GROUP BY type, aging_bucket
ORDER BY type, aging_bucket;

-- 2. Bank Reconciliation audit summary
SELECT
    status,
    COUNT(*) AS txn_count,
    ROUND(SUM(signed_amount), 2) AS expected_brl,
    ROUND(SUM(COALESCE(bank_amount, 0)), 2) AS bank_brl,
    ROUND(SUM(COALESCE(diff, 0)), 2) AS variance_brl
FROM reconciliation_output
GROUP BY status
ORDER BY txn_count DESC;

-- 3. Top entities by open payable/receivable exposure
SELECT
    entity,
    type,
    ROUND(SUM(amount_brl), 2) AS open_balance_brl
FROM invoices_ap_ar
WHERE paid_flag = 0
GROUP BY entity, type
ORDER BY open_balance_brl DESC;