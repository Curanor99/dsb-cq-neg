-- Compares the returned quantities of items in selected categories and manager range that were
-- returned through both the store and the catalog channel in the months of four selected return dates,
-- filtered by return price and return reason. Excludes items that were also returned through the web
-- channel in the same months under the same filters. Replaces the original web-returns CTE and its join
-- with a NOT EXISTS block; deviation and average are computed over the two remaining channels.

define YEAR = random(1998, 2002, uniform);
define RETURNED_DATE_ONE=date([YEAR]+"-01-01",[YEAR]+"-03-24",sales);
define RETURNED_DATE_TWO=date([YEAR]+"-04-01",[YEAR]+"-06-24",sales);
define RETURNED_DATE_THREE=date([YEAR]+"-07-01",[YEAR]+"-9-24",sales);
define RETURNED_DATE_FOUR=date([YEAR]+"-10-01",[YEAR]+"-11-24",sales);
define CATEGORY = sulist(dist(categories,1,1), 2);
define PRICE = range(random(1, 300, uniform), 10);
define REASON = sulist(random(1, 75, uniform), 5);
define MANAGER=range(random(1, 100,uniform), 10);

define _LIMIT=100;

with sr_items as
(select i_item_id item_id,
        sum(sr_return_quantity) sr_item_qty
 from store_returns,
      item,
      date_dim
 where sr_item_sk = i_item_sk
   and d_date in
       (select d_date
        from date_dim
        where d_month_seq in
              (select d_month_seq
               from date_dim
               where d_date in ('[RETURNED_DATE_ONE]','[RETURNED_DATE_TWO]','[RETURNED_DATE_THREE]','[RETURNED_DATE_FOUR]')))
   and sr_returned_date_sk = d_date_sk
   and i_category IN ('[CATEGORY.1]', '[CATEGORY.2]')
   and i_manager_id BETWEEN [MANAGER.begin] and [MANAGER.end]
   and sr_return_amt / sr_return_quantity between [PRICE.begin] and [PRICE.end]
   and sr_reason_sk in ([REASON.1], [REASON.2], [REASON.3], [REASON.4], [REASON.5])
 group by i_item_id),
cr_items as
(select i_item_id item_id,
        sum(cr_return_quantity) cr_item_qty
 from catalog_returns,
      item,
      date_dim
 where cr_item_sk = i_item_sk
   and d_date in
       (select d_date
        from date_dim
        where d_month_seq in
              (select d_month_seq
               from date_dim
               where d_date in ('[RETURNED_DATE_ONE]','[RETURNED_DATE_TWO]','[RETURNED_DATE_THREE]','[RETURNED_DATE_FOUR]')))
   and cr_returned_date_sk = d_date_sk
   and i_category IN ('[CATEGORY.1]', '[CATEGORY.2]')
   and i_manager_id BETWEEN [MANAGER.begin] and [MANAGER.end]
   and cr_return_amount / cr_return_quantity between [PRICE.begin] and [PRICE.end]
   and cr_reason_sk in ([REASON.1], [REASON.2], [REASON.3], [REASON.4], [REASON.5])
 group by i_item_id)
[_LIMITA] select [_LIMITB] sr_items.item_id
       ,sr_item_qty
       ,sr_item_qty/(sr_item_qty+cr_item_qty)/2.0 * 100 sr_dev
       ,cr_item_qty
       ,cr_item_qty/(sr_item_qty+cr_item_qty)/2.0 * 100 cr_dev
       ,(sr_item_qty+cr_item_qty)/2.0 average
from sr_items
    ,cr_items
where sr_items.item_id = cr_items.item_id

  -- Exclude items that were also returned through the web in the same months.
  and not exists (
      select 1
      from web_returns wr, item i3, date_dim d3
      where wr.wr_item_sk = i3.i_item_sk
        and i3.i_item_id = sr_items.item_id
        and wr.wr_returned_date_sk = d3.d_date_sk
        and d3.d_date in
            (select d_date
             from date_dim
             where d_month_seq in
                   (select d_month_seq
                    from date_dim
                    where d_date in ('[RETURNED_DATE_ONE]','[RETURNED_DATE_TWO]','[RETURNED_DATE_THREE]','[RETURNED_DATE_FOUR]')))
        and i3.i_category IN ('[CATEGORY.1]', '[CATEGORY.2]')
        and i3.i_manager_id BETWEEN [MANAGER.begin] and [MANAGER.end]
        and wr.wr_return_amt / wr.wr_return_quantity between [PRICE.begin] and [PRICE.end]
        and wr.wr_reason_sk in ([REASON.1], [REASON.2], [REASON.3], [REASON.4], [REASON.5])
  )
order by sr_items.item_id
        ,sr_item_qty
[_LIMITC];
