### AGENTS.md

AGENTs.md file indluces stack, run/test commands, project rules, and docsfirst/read-first guardrails.   

### AI code reivew mini-log

Reviewed commit db09558 ("fix the broken test"), the commit was to fix the broken test that I broke  intentionally.  `tests/test_tasks.py:179`.

1. I was fixing the test, but I put 400 instead of 200.
2. I did not notice that the test is still broken.
3. I used AI to compare the diff, it notified me that the test is still broken and the status should be 200.
4. I changed it back to 200 and all tests passed.


### AI Security mini-review

No login is needed to use this app, so anyone who can reach the API can create, read, change, or delete tasks. That's fine for a learning project running on my own machine, but it would be a real problem if this ever got deployed or shared. 
Evidence: app/main.py:53, app/main.py:87, app/main.py:128, and readme.md:177, which says outright that there is no authentication.  
Grade: Valid  

There's no limit on how long text fields or search terms can be, and every task list request scans all tasks in memory looking for matches. That's an okay shortcut for a small course project, but it could slow things down or use too much memory if someone sent large or bad input on purpose.  
Evidence: app/models.py:20-28, 54-62, app/main.py:87-94, and app/storage.py:64-78.  
Grade: Valid  

The update model permits setting title or description to null, but the response model says those fields must always be strings, and updates skip the normal validation step. So it's possible to end up with a task stored in a shape that shouldn't be allowed. I'm not fully sure it would actually break a request, but the code does allow it. 
Evidence: app/models.py:54-62, 82-89, 92-103 and app/storage.py:115-122. The tests only cover normal updates, not null updates (tests/test_tasks.py).  
Grade: Valid

### Manual check

I reproduced the null-update finding with a live PATCH/GET against a TestClient, confirming title really gets persisted as null. The test did not tackle this scenario.


### Rejected or corrected aI output.

AI did not want to accept the status transmission from a status to the same value.

I did not accept it and I gave a new prompt that says explicitly that changing from status to the same value is acceptable. because maybe the end-user is changing another field rather than the status.

### Ownership statement

I have worked hard to finish this project.  
I used many AI tool to complete it, I have read every prompt and asnwer given by AI.  
The solution has tests with a good coverage percent.  
