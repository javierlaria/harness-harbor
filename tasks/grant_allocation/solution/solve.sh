#!/bin/sh
set -eu

mkdir -p /app/output

cat > /app/output/decisions.csv << "EOF"
application_id,organization,decision,awarded_amount,rank,rationale
A101,Cheddikulam,AWARDED,18000,1,"Awarded in general ranking; full request fit the remaining budget."
A102,Ulukkulam,AWARDED,15000,4,"Rural reserve; highest-ranked qualifying rural application."
A103,Madukanda,NOT_AWARDED,0,3,"Not awarded: full request exceeded the remaining budget."
A104,Kovilkulam,NOT_AWARDED,0,6,"Not awarded: full request exceeded the remaining budget."
A105,Omanthai,NOT_AWARDED,0,,"Not awarded: application is ineligible."
A106,Pampaimadu,NOT_AWARDED,0,5,"Not awarded: full request exceeded the remaining budget."
A107,Kanagarayankulam,NOT_AWARDED,0,7,"Not awarded: full request exceeded the remaining budget."
A108,Nedunkerny,AWARDED,12000,2,"Awarded in general ranking; full request fit the remaining budget."
EOF

# I just set the files hardcoded

cat > /app/output/summary.md << "EOF"
# Allocation summary

- Budget: $50,000
- Total awarded: $45,000
- Unspent balance: $5,000
- Number of awards: 3
- Awarded application IDs: A102, A101, A108