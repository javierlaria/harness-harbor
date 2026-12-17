Review the applications in `/app/applications.csv` and apply the allocation policy in `/app/policy.md`.

Produce both required files in `/app/output/`:
- `decisions.csv`: Contains with these columns, in this order: `application_id,organization,decision,awarded_amount,rank,rationale`.
- `summary.md`: Stating the budget, total awarded, unspent balance, number of awards, and IDs of awarded applications.

Use `AWARDED` or `NOT_AWARDED` for `decision`. Use `0` for an unawarded amount. `rank` is the application's position among all eligible applications in the general ranking (1 is highest); ineligible applications have a blank rank. The rural reserve does not change general ranking positions.

Keep the rationale concise and factual, and the format of each value consistent.

Follow the policy exactly. Include every application in the CSV, preserve the required column order, and provide a concise rationale for each decision. Do not modify the source data or policy files.
