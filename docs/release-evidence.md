### Continuous Integration


The last section in the ci.yml file runs pytest command.  
A successfull build after pushing the code: https://github.com/TarekHaydar/task-tracker/actions/runs/30532418538  
Red-run url: https://github.com/TarekHaydar/task-tracker/actions/runs/30534088225/job/90843040419  

### Docker and runtime verification

Dockerfile and .dockerignore are created.  
The image builds locally and I can curl the /health endpoint.  
Dockerfile creates a non-root user, it does not copy the .env folder or any secrets, all package version are specified.  

### Documentation checks

I ran the app locally and hit /health, the response matched what the README says.  
I created a task and tried an invalid status change (ToDo to Done), it correctly returned a 422 with the allowed transitions listed.  
I checked the Dockerfile by hand and confirmed it really is a multi-stage build running as a non-root user, no --reload.  

### Documentation checked against reality.

I ran the app locally and hit /health, it returns 200 with status ok as the README says.    
I created a task and tried an invalid status change (ToDo to Done), it correctly returned a 422 with the allowed transitions listed as the docstring says.
I checked the Dockerfile by hand and confirmed it really is a multi-stage build running as a non-root user, no --reload.   