# Account Access And Login Support

## Password Reset
Customers can reset their password using the "Forgot password" link on the login page.
Password reset links expire after 30 minutes.

## SSO Issues
For SSO-enabled workspaces:
- only workspace admins can change SSO settings
- support agents cannot disable SSO on behalf of the customer
- if SSO is failing for multiple users, collect timestamps, affected email domains, and IdP name

## Email Change
Email changes require:
- successful login to the current account, or
- verification by the workspace admin

Support must not change the login email based only on an inbound email request.

## Locked Accounts
An account may be temporarily locked after 10 failed login attempts within 15 minutes.
Temporary locks are automatically removed after 30 minutes.

## Escalation Rule
Escalate if:
- the customer cannot access the billing owner account
- the issue involves suspected account takeover
- legal ownership of the account is disputed
