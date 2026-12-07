# D1 usage report 2026-12-07T16:59:10Z

## Databases
```
npm warn deprecated node-domexception@1.0.0: Use your platform's native DOMException instead

[31m✘ [41;31m[[41;97mERROR[41;31m][0m [1mA request to the Cloudflare API (/accounts/<account>/d1/database) failed.[0m

  Authentication error [code: 10000]


📎 It looks like you are authenticating Wrangler via a custom API token set in an environment variable.
Please ensure it has the correct permissions for this operation.

Getting User settings...
👋 You are logged in with an User API Token, associated with the email apocf1modding@gmail.com.
ℹ️  The API Token is read from the CLOUDFLARE_API_TOKEN environment variable.
┌───────────────────────────────────┬──────────────────────────────────┐
│ Account Name                      │ Account ID                       │
├───────────────────────────────────┼──────────────────────────────────┤
│ Apocf1modding@gmail.com's Account │ <account> │
└───────────────────────────────────┴──────────────────────────────────┘
🔓 To see token permissions visit https://dash.cloudflare.com/profile/api-tokens
🎢 Membership roles in "Apocf1modding@gmail.com's Account": Contact account super admin to change your permissions.
- Super Administrator - All Privileges
🪵  Logs were written to "/home/runner/.config/.wrangler/logs/wrangler-2026-12-07_16-59-31_919.log"
```

## Totals today by database (GraphQL)
```
{"data":{"viewer":{"accounts":[{"d1AnalyticsAdaptiveGroups":[{"dimensions":{"databaseId":"04585efb-6c4e-4295-8af3-d68b2e090681","date":"2026-12-07"},"sum":{"readQueries":9733,"rowsRead":4371919,"rowsWritten":19870,"writeQueries":8437}}]}]}},"errors":null}
```
