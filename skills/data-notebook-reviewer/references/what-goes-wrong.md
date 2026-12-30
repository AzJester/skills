# What goes wrong in data notebooks

Read this with the notebook open. The script finds patterns. These are the questions behind them.

Platform facts were checked against Microsoft's documentation on December 29, 2026. Features and prices move, so check anything you are about to put a number on.

## Contents

1. Know what one row means
2. Joins
3. Missing data and other quiet damage
4. Rates and averages
5. Checks before the write
6. Running it again
7. Money
8. Databricks
9. Microsoft Fabric
10. Government clouds
11. Proving it
12. Checks you can paste in

## 1. Know what one row means

This is the whole review in one habit. For every table and every step, write down what one row is: one order, one order line, one customer for each month. Then watch it change.

| Step | One row is | Key | Rows |
| --- | --- | --- | --- |
| orders | one order | order_id | 1.2 million |
| joined to customers | should still be one order | order_id | ? |
| after grouping | one region for each month | region, month | ? |

If a join should not change what a row is, the row count must not change. If nobody can say what one row is, that is the first finding.

## 2. Joins

- **Rows multiply.** The right side has two rows for a key, so every match doubles. Totals go up and nothing errors. Look for repeats in the key on both sides.
- **Somebody hid it.** `dropDuplicates` or `DISTINCT` after a join is often a patch over this. The count looks right again and the sums are still wrong.
- **Rows vanish.** An inner join drops whatever has no match. A left join does the same if a later filter tests a column from the right side.
- **Missing keys never match.** Null is not equal to null. Two unknown customers do not join to each other, and `NOT IN` against a list with one null returns nothing at all.
- **Keys that look alike.** Trailing spaces, capitals, leading zeros, a number stored as text, a date with a time on it. A cast inside the join is a sign that someone met this and patched over it.
- **The right row for the date.** Prices, rates and job titles change. Joining on the ID alone brings back every version, or today's version for last year's order.
- **Totals after the join.** Summing an order total after joining order lines counts it once for each line.

## 3. Missing data and other quiet damage

- **A blank wipes out the sum.** `amount * (1 - discount)` is null when the discount is blank, and a `fillna(0)` after it makes the whole sale disappear. Fill the blank column first, and only if blank really means none.
- `fillna(0)` turns "we do not know" into "none." Averages fall and gaps disappear.
- `dropna()` with no columns named drops a row for a gap in a field nobody uses. How many went?
- `dropDuplicates` on a key keeps any one of the rows. If they differ, which one is right?
- `first`, `last` and `row_number` need an order, and the order needs to be unique, or the answer changes from run to run. Ordering by a column you also group by is no order at all.
- Money in float or double drifts. Use decimal.
- `union` in PySpark lines columns up by position. Two tables with the same columns in a different order mix silently.
- Time zones. A day in UTC is not a day in Chicago.
- A `limit` or a sample left over from testing. After a sort it is a top-ten list, and fine.
- **The filter that is not there.** Test orders, canceled orders, last year, the other business unit. Compare the code with what the number is supposed to mean, part by part.
- **Errors that cancel.** Doubled rows push a total up while lost rows pull it down, so a number can look about right and be wrong twice.
- **A label that lies.** The comment says 90 and the code says 0.95. The variable called `month` is set at the top and the filter has a month typed in.
- **The wrong source.** Follow each path and table name to where it really points. A workspace or catalog with dev or test in its name is worth a question.

## 4. Rates and averages

A rate has a top and a bottom, and each can be wrong by itself.

- **What belongs at the bottom?** Say it in words, then count it straight from the source. Orders that never arrived, people who never answered and cases still open are the ones that go missing.
- **Lost rows flatter a rate.** Drop the lines that never came and on-time delivery goes up. The worst supplier gains the most.
- **`AVG` skips blanks.** After a left join, a row with no match scores blank and not 0, so the average leaves it out. Changing `JOIN` to `LEFT JOIN` fixes nothing until the blank counts as a miss: `CASE WHEN ... THEN 1 ELSE 0 END`.
- **An average of averages.** Twelve supplier rates averaged give the one with 16 lines as much say as the one with 199. Add up the tops, add up the bottoms and divide once.
- **Rounded too soon.** Round once, at the end.
- **Few rows.** Put the count next to every rate. A rate built on three rows says very little.

## 5. Checks before the write

A notebook that writes a table should stop itself when something is off:

1. Did anything arrive? Zero rows should stop the run, not empty the table
2. Is the count in the usual range?
3. Is the key there, and is it unique?
4. Are required columns filled?
5. Do the totals match the source?

A check that prints is not a check. It has to stop the run and tell someone. An `except` that prints and carries on turns a failure into a green light.

## 6. Running it again

Every job gets run twice someday. Ask what happens.

- Append adds everything a second time. Look for a column that says which month or run each row belongs to. Without one, nobody can tell the copies apart or take one back out.
- Overwrite with a late or empty source replaces good data with nothing. Replace only the slice you loaded: `replaceWhere`, or dynamic partition overwrite.
- MERGE is the usual answer, and it needs one source row for each key. With two, it fails or updates the wrong way.
- A filter on today's date cannot rebuild last Tuesday. Pass the date in.
- Steps that write one after another leave half a result when the third one fails.

## 7. Money

Ask for the numbers before giving any: how often it runs, for how long, on what compute and what it costs now. Never quote a saving you did not work out from their own figures.

Biggest first, usually:

1. **Compute that sits idle.** Scheduled work on interactive compute, no automatic shutdown, a stream running all day for data that lands once
2. **Doing it all again.** Reprocessing every row each night when a few thousand changed
3. **A job inside a loop.** Forty regions, forty queries, where one grouped query does it
4. **Work on one machine.** `collect`, `toPandas`, `repartition(1)`. The rest of the cluster waits and bills
5. **Python functions row by row** where a built-in function exists
6. **Counting and displaying.** Every `count` and `display` reads the data again

Then ask whether anyone uses the output. The cheapest job is the one you turn off.

## 8. Databricks

- Scheduled work belongs on job compute or serverless. All-purpose compute bills at a higher rate, and it stops after idle time instead of when the job ends.
- Interactive compute needs automatic termination turned on.
- `availableNow` processes what is waiting, then stops. It suits incremental work that does not need low latency.
- **Primary and foreign keys are not enforced.** They are notes. A table can declare a primary key and still hold repeats. NOT NULL and CHECK constraints are enforced.
- Pipeline expectations can warn, drop or fail. Find out which one was chosen, and who reads the warnings.
- Pass values into SQL with parameter markers, not by gluing strings: `spark.sql("... WHERE day = :d", args={"d": day})`
- `system.billing.usage` shows what a job really cost. It runs a few hours behind. The job ID is filled in for jobs on job compute or serverless. For a job on all-purpose compute it is blank, so look it up by cluster ID and expect other people's work in the same bill.
- `DESCRIBE HISTORY schema.table` lists every write to a Delta table, with the time, the user and, if a scheduled job did it, the job. By default it goes back 30 days. Use it to work out how long a wrong number has been out. The old rows themselves may be gone after 7 days, so pull them soon if you need them. The command works in Fabric too.

## 9. Microsoft Fabric

- Everything draws on one shared capacity. A wasteful notebook slows other people's reports.
- Spark work on the shared capacity is a background operation, and its use is spread over 24 hours. One heavy run tonight is still being paid for tomorrow. With autoscale billing for Spark, jobs bill on their own instead.
- An interactive session keeps running until it times out, 20 minutes by default. `notebookutils.session.stop()` ends it. In a pipeline the session stops when the code finishes.
- The Capacity Metrics app shows what each notebook run used.
- A notebook keeps the ID of its default lakehouse. Moved to another workspace, it may still point at the old one, so check where it really writes.

## 10. Government clouds

Features arrive later there, and some never do. Before you recommend one, check that it exists in the customer's cloud.

- Fabric in GCC High has notebooks, lakehouses, Spark jobs, pipelines and warehouses. As of December 29, 2026 it did not have workspace monitoring, workspace identity or customer-managed keys, and Microsoft listed its FedRAMP High authorization as still under assessment: https://learn.microsoft.com/fabric/enterprise/us-government-community-cloud-high
- Azure Databricks on Azure Government has its own feature list, and the older government regions lack Unity Catalog: https://learn.microsoft.com/azure/databricks/security/privacy/gov-cloud

## 11. Proving it

A join you call wrong should come with the query that shows it. `--proof` prints these for joins it can read. For the rest, return counts and totals, never keys or rows:

```sql
-- How many keys repeat? Should be 0
SELECT COUNT(*) AS repeated_keys FROM (SELECT customer_id FROM customers GROUP BY customer_id HAVING COUNT(*) > 1) AS r;

-- How many orders find no customer?
SELECT COUNT(*) AS no_match FROM orders o LEFT ANTI JOIN customers c ON o.customer_id = c.customer_id;

-- Rows before and after
SELECT (SELECT COUNT(*) FROM orders) AS before_join,
       (SELECT COUNT(*) FROM orders o LEFT JOIN customers c ON o.customer_id = c.customer_id) AS after_join;

-- Does the total survive the join?
SELECT (SELECT SUM(amount) FROM orders) AS source_total,
       (SELECT SUM(o.amount) FROM orders o LEFT JOIN customers c ON o.customer_id = c.customer_id) AS after_join;
```

If you can reach the data, run them, read only. If you cannot, hand them over and say the finding waits on the answer.

## 12. Checks you can paste in

Tested on Spark 4.0.1. Change the names and the limits to fit. Each one stops the run, so the schedule shows red instead of green.

```python
from pyspark.sql import functions as F

def stop_if(problem, why):
    """Stop the run, so a bad load cannot pass for a good one."""
    if problem:
        raise ValueError(why)

rows = orders.count()
total = orders.agg(F.sum("amount")).first()[0]
stop_if(rows == 0, "orders is empty")
stop_if(orders.filter("order_id IS NULL OR amount IS NULL").count() > 0, "orders has a blank ID or amount")
stop_if(customers.groupBy("customer_id").count().filter("count > 1").count() > 0, "customers repeats an ID")

joined = orders.join(customers, "customer_id", "left")

stop_if(joined.count() != rows, "the join changed the number of orders")
stop_if(round(joined.agg(F.sum("amount")).first()[0] - total, 2) != 0, "the join changed the total")
stop_if(joined.filter("segment IS NULL").count() > rows * 0.01, "over 1 percent of orders have no customer")
```

Put the checks before the write, never after it. Agree on the 1 percent with whoever owns the number.
