### When I reach for AI first

AI helped me with many points during this course. It was a good partner to do brainstorming. I asked it to ask my clarification questions while doing brainstorming, this opened up my eyes on points that I did not think of.  
The quality of the code was pretty good, and the tests written by it covered the most of scenarios and cases.  

### When I do not reach for AI first

Many ideas that look make sense for human, I found my self have to say it and explain explicitly to AI. this slow me down a little bit.  
Another points, I felt that I need to pay more attention to the generated files by AI that they dont have an security leakage and sharing any secrets, etc...  

### My non-negotiables

- In AGENTS.md we have statement do not expose any secrets.  
- I never paste API keys, credentials, tokens...  
- I dont feed any production data  
- I review every answer given by AI.  
- Verify tests that they can fail, so you I know they are actually testing something.  

## My Review rules

Inspecting diffs:  
- Read the whole diff
- Check the changed lines, compare with the old lines, and ask myself or AI what that had to be changed
- Double check that the change did not brake any rule, remove any validations
- Run the tests

Executed commands:
- I read the command before executing it.
- I read the description of that this command do
- Have a quick look if it deletes files, remove directly, checkout git branch, etc...   

Reject bad suggestions:
- I look on evidence so I search for the file and and lines
- If I reject the suggestion, maybe I can write my opinion on a decision document telling the rejection reason  

### What I am still figuring out

- I found that all AI coding agents that we have tried are usefull.  
- I will stay away from cursor because I dont want to use another IDE rather than VS code.  
- I felt comfortable with Claude code. The interface is pretty easy to use with VS code.  
- Chatgpt was great in brainstorming and asking clarification questions.  

### Decision Card

- I use AI to help me plan and write new features.
- I ask AI to review my code and find possible issues.
- I use AI to help find the cause of errors and suggest fixes.
- I use AI to understand and fix infrastructure and deployment issues. I check the changes before applying them.
- I never share passwords, API keys, secrets, or sensitive data with AI.
- AI helps me. I make the final decision. I test and review the code before using it.
