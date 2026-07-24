# Reflection

I used two AI tools to build this project. Each tool had a different job.

First, I used ChatGPT to brainstorm ideas. I talked with it about the new features, like due dates and search. We discussed different ideas together. After that, we agreed on the user stories. This step happened before any code was written. It helped me think about the feature from the user's point of view.

Second, I used Claude Code to write the real code. This tool wrote the backend code and the UI code for me. It changed the Python files and the HTML file. It also wrote the tests for these features.

One good thing about Claude Code was the plan mode. Before writing any code, it switched to plan mode. In this mode, it asked me clarification questions. For example, it asked me if the overdue status should be checked on the backend or on the frontend. It also asked me if a "Done" task should still count as overdue. These questions helped me notice small details in the requirements that I did not think about at first. Without these questions, some rules in the app would be wrong or unclear.

However, the coding agent also slowed me down sometimes. When I asked for small UI changes, like moving a button or changing one label, the agent took more time than I expected. Small changes felt slower than they should be, because the agent read many files before it changed one line.

There was one moment where my review changed the result. The AI wrote a test that expected an error (422) when a task's status did not change. But this was wrong. In this app, keeping the same status is allowed and should return success (200). I reviewed the test and the code together. I saw that the business rule was correct, but the test was wrong. So I fixed the test myself. This shows why a human review step is important, even when the AI writes the tests.

Overall, using AI tools was helpful for this project. ChatGPT was good for early planning. Claude Code was good for writing code fast and asking good questions. But I still needed to check its work carefully, especially for small details and for tests.
