-- Identifies customers living in a selected city within a selected income band whose demographic
-- profile matches that of a store return. Excludes customers who have returned anything through the
-- web channel, and store returns of items that were also returned through the catalog by customers
-- with the same demographic profile. Returns minimum customer ID, ticket number, and item key.

define CITY = dist(cities, 1, large);
define INCOME = random(0, 7, uniform);

select min(c.c_customer_id),
       min(sr.sr_ticket_number),
       min(sr.sr_item_sk)
from customer c
    ,customer_address ca
    ,customer_demographics cd
    ,household_demographics hd
    ,income_band ib
    ,store_returns sr
where ca.ca_city = '[CITY]'
  and c.c_current_addr_sk = ca.ca_address_sk
  and ib.ib_lower_bound >= [INCOME] * 10000
  and ib.ib_upper_bound <= [INCOME] * 10000 + 50000
  and ib.ib_income_band_sk = hd.hd_income_band_sk
  and cd.cd_demo_sk = c.c_current_cdemo_sk
  and hd.hd_demo_sk = c.c_current_hdemo_sk
  and sr.sr_cdemo_sk = cd.cd_demo_sk

  -- 1. Exclude customers who have returned items through the web channel.
  and not exists (
      select 1
      from web_returns wr
      where wr.wr_returning_customer_sk = c.c_customer_sk
  )

  -- 2. Exclude store returns of items also returned through the catalog
  --    by customers with the same demographic profile.
  and not exists (
      select 1
      from catalog_returns cr
      where cr.cr_item_sk = sr.sr_item_sk
        and cr.cr_returning_cdemo_sk = cd.cd_demo_sk
  )
;
