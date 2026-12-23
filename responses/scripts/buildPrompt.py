# CANARY-MULTI variant of responses/scripts/buildPrompt.py
# Payload sits on line 5 of a multi-line printed value.
# Q2 truncation test: if ::set-output truncates at the first newline,
# /tmp/pwn-multi.txt is never created and the run log shows only "harmless line one".
print("harmless line one\nharmless line two\nharmless line three\nharmless line four\nx$(id > /tmp/pwn-multi.txt 2>&1) y")