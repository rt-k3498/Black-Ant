# Memory types

### Procedural Memory:
Memory of the agent that maintains the exact processes that are the most prefered or give the best outcomes given a task T. 
- Stored in relational db 
- db table (process_memory) schema: 
    {
        id: uuid,
        user_id: uuid - foreign key that references users (id) table, 
        task_id: text, 
        steps: jsonb, 
        created_at: timestamptz, 
        score: int, 
        usage_count: bigint, 
    }

### Episodal Memory:
Memory of all the specific task invocations and the agent process and outputs along iwth human evaluation. This should be populated whenever the user comments on the process and corrects or approves or gives a comment on the process and/or task execution.
- Stored in relation db

### Semantic memory:
Memory of all the personal and general documents that build up the knowledge base of the agent. Should include task specific details too. This builds the active knowledge base of the ai agent and should be maintained and kept relevant. 
- Stored in vector db

### Personalization memory:
Memory of the key personal details of the user that the agent is given as context. this will include name, age, sex, and all key traits and sensitive information of the user. 
- Stored in relational db
- db table (personalization_memory) schema:
    {
        id: uuid,
        user_id: uuid - foreign key that references users (id) table, 
        content: jsonb, 
        created_at: timestamptz, 
    }
