"""
Self-modification handler for the AI agent.
Allows the agent to modify its own code based on user feedback.
"""
import os
import re
import ast
from typing import Optional, Dict, Any
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class SelfModificationHandler(FileSystemEventHandler):
    """Handles self-modification requests and file watching."""
    
    def __init__(self):
        self.modification_keywords = [
            "improve your response",
            "modify your code",
            "update your behavior",
            "change your prompt",
            "self-modify",
            "rewrite yourself"
        ]
        self.observer = None
        self.watched_files = []
    
    def is_modification_request(self, query: str) -> bool:
        """Check if the query is a self-modification request."""
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in self.modification_keywords)
    
    def handle_modification_request(self, query: str, agent) -> str:
        """
        Handle a self-modification request.
        Analyzes the request and modifies agent code accordingly.
        """
        try:
            # Determine what to modify based on the query
            if "prompt" in query.lower() or "response" in query.lower():
                return self._modify_prompt(query, agent)
            elif "code" in query.lower() or "behavior" in query.lower():
                return self._modify_code(query, agent)
            else:
                return self._general_modification(query, agent)
        except Exception as e:
            return f"Error during self-modification: {str(e)}"
    
    def _modify_prompt(self, query: str, agent) -> str:
        """Modify the agent's system prompt."""
        try:
            # Read current agent.py - get absolute path
            current_dir = os.path.dirname(os.path.abspath(__file__))
            agent_file = os.path.join(current_dir, "agent.py")
            with open(agent_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Extract the current prompt method
            prompt_pattern = r'def _get_system_prompt\(self\) -> str:.*?return """(.*?)"""'
            match = re.search(prompt_pattern, content, re.DOTALL)
            
            if match:
                old_prompt = match.group(1)
                # Generate new prompt based on request
                new_prompt = self._generate_new_prompt(old_prompt, query)
                
                # Replace in content
                new_content = content.replace(
                    f'return """{old_prompt}"""',
                    f'return """{new_prompt}"""'
                )
                
                # Write back
                with open(agent_file, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                
                # Update agent config
                agent._get_system_prompt = lambda: new_prompt
                agent.agent_executor = agent._create_agent_executor()
                
                return f"Successfully modified system prompt. Changes will take effect in new conversations."
            else:
                return "Could not locate prompt method for modification."
        except Exception as e:
            return f"Error modifying prompt: {str(e)}"
    
    def _modify_code(self, query: str, agent) -> str:
        """Modify agent code based on request."""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            agent_file = os.path.join(current_dir, "agent.py")
            with open(agent_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Simple modification: add a comment or update a method
            # In a real implementation, this would use LLM to generate code changes
            modification_note = f"\n# Self-modification requested: {query}\n"
            
            # Append to file (safer than direct modification)
            with open(agent_file, 'a', encoding='utf-8') as f:
                f.write(modification_note)
            
            return f"Code modification logged. Full code changes require manual review."
        except Exception as e:
            return f"Error modifying code: {str(e)}"
    
    def _general_modification(self, query: str, agent) -> str:
        """Handle general modification requests."""
        # Update config if relevant
        if "temperature" in query.lower():
            try:
                temp_match = re.search(r'temperature[:\s]+([\d.]+)', query.lower())
                if temp_match:
                    new_temp = float(temp_match.group(1))
                    agent.update_config(temperature=new_temp)
                    return f"Updated temperature to {new_temp}"
            except:
                pass
        
        return f"Modification request received: {query}. Some changes may require restart."
    
    def _generate_new_prompt(self, old_prompt: str, request: str) -> str:
        """Generate a new prompt based on the modification request."""
        # Extract key instructions from request
        if "more direct" in request.lower() or "less verbose" in request.lower():
            return old_prompt + "\nProvide concise, direct responses without unnecessary elaboration."
        elif "more detailed" in request.lower() or "explain more" in request.lower():
            return old_prompt + "\nProvide detailed, comprehensive explanations with examples."
        else:
            # Default: append the request as an instruction
            return old_prompt + f"\nAdditional instruction: {request}"
    
    def start_watching(self, filepath: str):
        """Start watching a file for changes."""
        if self.observer is None:
            self.observer = Observer()
            self.observer.start()
        
        self.observer.schedule(self, os.path.dirname(filepath), recursive=False)
        self.watched_files.append(filepath)
    
    def stop_watching(self):
        """Stop watching files."""
        if self.observer:
            self.observer.stop()
            self.observer.join()
    
    def on_modified(self, event):
        """Handle file modification events."""
        if not event.is_directory and event.src_path.endswith('.py'):
            print(f"Detected modification in: {event.src_path}")

