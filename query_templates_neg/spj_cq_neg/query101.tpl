-- Identifies customers in selected states and household segments who returned an item bought in a
-- store during a selected year and then purchased the same item through the web channel within 90 days
-- of the return. Filters by item category, discount, income band, and buying potential. Excludes web
-- purchases that were themselves returned and customers who also bought the item through the catalog.
-- Returns minimum customer key, item key, store ticket number, and web order number.

define YEAR = random(1998,2000,uniform);
define CATEGORY = sulist(dist(categories,1,1), 3);
define STATE= sulist(dist(fips_county, 3, 1), 5);
define INCOME = range(random(0, 20, uniform), 30);
define BUY_POTENTIAL = dist(buy_potential, 1, 2);
define DISCOUNT = RANGE(RANDOM (0, 100, UNIFORM), 20);

select min(c.c_customer_sk), min(ss.ss_item_sk), min(sr.sr_ticket_number), min(ws.ws_order_number)
FROM
store_sales ss,
store_returns sr,
web_sales ws,
date_dim d1,
date_dim d2,
item i,
customer c,
customer_address ca,
household_demographics hd
WHERE
ss.ss_ticket_number = sr.sr_ticket_number
AND ss.ss_customer_sk = ws.ws_bill_customer_sk
AND ss.ss_customer_sk = c.c_customer_sk
AND c.c_current_addr_sk = ca.ca_address_sk
AND c.c_current_hdemo_sk = hd.hd_demo_sk
AND ss.ss_item_sk = sr.sr_item_sk
AND sr.sr_item_sk = ws.ws_item_sk
AND i.i_item_sk = ss.ss_item_sk
AND i.i_category IN ('[CATEGORY.1]', '[CATEGORY.2]', '[CATEGORY.3]')
AND sr.sr_returned_date_sk = d1.d_date_sk
AND ws.ws_sold_date_sk = d2.d_date_sk
AND d2.d_date between d1.d_date AND (d1.d_date + interval '90 day')
AND ca.ca_state in ('[STATE.1]', '[STATE.2]', '[STATE.3]', '[STATE.4]', '[STATE.5]')
AND d1.d_year = [YEAR]
AND hd.hd_income_band_sk BETWEEN [INCOME.begin] AND [INCOME.end]
AND hd.hd_buy_potential = '[BUY_POTENTIAL]'
AND ss.ss_sales_price / ss.ss_list_price BETWEEN [DISCOUNT.begin] * 0.01 AND [DISCOUNT.end] * 0.01

-- 1. Exclude web purchases that were returned.
AND NOT EXISTS (
    SELECT 1
    FROM web_returns wr
    WHERE wr.wr_item_sk = ws.ws_item_sk
      AND wr.wr_order_number = ws.ws_order_number
)

-- 2. Exclude customers who also bought the item through the catalog.
AND NOT EXISTS (
    SELECT 1
    FROM catalog_sales cs
    WHERE cs.cs_bill_customer_sk = ss.ss_customer_sk
      AND cs.cs_item_sk = ss.ss_item_sk
)
;
