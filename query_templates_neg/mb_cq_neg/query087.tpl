-- Counts distinct combinations of customer last name, first name, and sales date for store purchases
-- within a 12-month period by customers born in a selected range, filtered by list price and wholesale
-- cost. Excludes combinations for which the same named customer also purchased through the catalog or
-- the web channel on the same date under the same price and cost filters. Rewrites the original EXCEPT
-- formulation with NOT EXISTS; customers with missing names are excluded, since names are matched by
-- equality.

define DMS = random(1176,1224, uniform);
define PRICE = range(random(1, 300, uniform), 10);
define BIRTH_YEAR = range(random (1925, 1993, uniform), 10);
define WHOLESALE_COST = range(random (0, 100, uniform), 10);

select count(*)
from (select distinct c.c_last_name, c.c_first_name, d.d_date
      from store_sales ss, date_dim d, customer c
      where ss.ss_sold_date_sk = d.d_date_sk
        and ss.ss_customer_sk = c.c_customer_sk
        and d.d_month_seq between [DMS] and [DMS]+11
        and ss.ss_list_price between [PRICE.begin] and [PRICE.end]
        and c.c_birth_year BETWEEN [BIRTH_YEAR.begin] AND [BIRTH_YEAR.end]
        and ss.ss_wholesale_cost BETWEEN [WHOLESALE_COST.begin] AND [WHOLESALE_COST.end]
        and c.c_last_name is not null
        and c.c_first_name is not null

        -- 1. Exclude customer/date combinations also purchased through the catalog.
        and not exists (
            select 1
            from catalog_sales cs, date_dim d2, customer c2
            where cs.cs_sold_date_sk = d2.d_date_sk
              and cs.cs_bill_customer_sk = c2.c_customer_sk
              and c2.c_last_name = c.c_last_name
              and c2.c_first_name = c.c_first_name
              and d2.d_date = d.d_date
              and cs.cs_list_price between [PRICE.begin] and [PRICE.end]
              and c2.c_birth_year BETWEEN [BIRTH_YEAR.begin] AND [BIRTH_YEAR.end]
              and cs.cs_wholesale_cost BETWEEN [WHOLESALE_COST.begin] AND [WHOLESALE_COST.end]
        )

        -- 2. Exclude customer/date combinations also purchased through the web.
        and not exists (
            select 1
            from web_sales ws, date_dim d3, customer c3
            where ws.ws_sold_date_sk = d3.d_date_sk
              and ws.ws_bill_customer_sk = c3.c_customer_sk
              and c3.c_last_name = c.c_last_name
              and c3.c_first_name = c.c_first_name
              and d3.d_date = d.d_date
              and ws.ws_list_price between [PRICE.begin] and [PRICE.end]
              and c3.c_birth_year BETWEEN [BIRTH_YEAR.begin] AND [BIRTH_YEAR.end]
              and ws.ws_wholesale_cost BETWEEN [WHOLESALE_COST.begin] AND [WHOLESALE_COST.end]
        )
     ) cool_cust
;
