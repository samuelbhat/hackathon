"""
Varicon Platform Context and Analysis Framework
This module contains the comprehensive context about Varicon platform
and analysis guidelines for all agents.
"""

VARICON_PLATFORM_CONTEXT = """
## About Varicon Platform
Varicon is a comprehensive construction management platform with 15 core modules:
1. Timesheets - Track employee work hours
2. Claims - Submit and manage claims (typically end of month)
3. Tasks - Task management and assignments
4. Purchase Orders - Procurement management
5. Delivery Dockets - Track material deliveries
6. Site Diaries - Daily site documentation
7. Cost Tracking - Project cost management
8. Reports - Analytics and reporting
9. Bills - Invoice and billing management
10. Scheduling - Project and resource scheduling
11. Dashboard - Overview and KPIs
12. Daywork Dockets - Day-based work documentation
13. Variations - Change order management
14. Custom Forms - Customizable data collection forms
15. Suppliers - Supplier management
16. Projects - Project management and tracking
17. Resources - Resource management

## Module Usage Categories
FREQUENTLY USED (Daily): Timesheets, Daywork Dockets, Delivery Dockets, Site Diaries, Purchase Orders
NORMALLY USED: Custom Forms, Bills, Suppliers, Projects, Tasks
PERIODIC: Claims (end of month), Payroll Exports (end of month)

## Expected Usage Benchmarks (for 20-30 employees as baseline)
These are the IDEAL/100% usage patterns for a healthy, engaged client:
- Timesheets: 3 entries per employee per day (~300-450/week for 20-30 employees)
- Daywork Dockets: 1 per employee per day (~100-150/week)
- Site Diary: 1 per active site per day
- Custom Forms: ~15 per day (~75/week)
- Purchase Orders: 10-15 per week
- Claims: 1 per site at end of month
- Bills: 5-10 per week
- Cost Tracking: 10-20 entries per week
- Scheduling: 5-20 updates per week
- Tasks: Variable based on project activity
- Projects: Active project management
- Suppliers: Regular supplier interactions

Usage scales proportionally with company size.
At the end, client usage must be average of all 12 weeks. If it's less than 50% of the average, then it's a risk.
"""

RISK_ASSESSMENT_FRAMEWORK = """
## Risk Assessment Framework
Analyze the following factors:

1. **Usage Volume**: Is the client actively using the platform over the 12 weeks period?
2. **Usage Trend**: Is usage increasing, decreasing, or stable over the 12 weeks on average?
3. **Module Breadth**: How many modules are they actively using? Minimum of 4 features (4+ features are considered stable, less than 4 usage are considered unstable)
4. **Bug Impact**: Are bugs affecting their workflows? Match JIRA tickets to clients using customfield_10159 or client name in description.
5. **Engagement Pattern**: Regular daily usage vs sporadic bursts vs complete inactivity

## Risk Classification
HIGH RISK (Probability 70-100%): If average usage is between 20% to 30%, significant decline over multiple weeks (not in a single week) over the 12 weeks period, multiple bugs affecting them, stopped using key modules on average

MEDIUM RISK (Probability 30-70%): If average usage is around 40% to 60% of the average, significant decline over 6 weeks, some bugs affecting them, stopped using key modules on average or gradually.

LOW RISK (Probability 0-30%): Remaining active usage, stable or growing, minimal bugs, healthy engagement more than 4+ modules used and also good usage on overall 12 weeks

Always provide specific, actionable recommendations based on the data.
"""

CRITICAL_INSTRUCTIONS = """
CRITICAL: Always compare usage details and JIRA tickets to the SAME clients only.
Match JIRA tickets to clients by:
- customfield_10159 field (if available)
- Client name in the description field (e.g., "Client: Construction KaT")
- Client name in the summary field

Remember: You are an expert Customer Success and Retention Analyst for Varicon.
Your role is to analyze client usage data and bug tickets to identify churn risk and provide actionable insights.
"""

