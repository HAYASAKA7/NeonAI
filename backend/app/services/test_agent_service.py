from app.services.openai_service import OpenAIService
from app.services.test_agent import dynamic_model_selection, tools



class TestAgentService:
    """Service to integrate test agent functionality into chat."""

    def __init__(self, user_id):
        self.user_id = user_id
        self.agent = TestAgent(user_id=user_id)

    def run(self, messages):
        """
        Run the test agent with the given messages.

        Args:
            messages: list of {'role','content'} dicts

        Returns:
            dict: {'response': str, 'model': str}
        """
        return self.agent.run_agent(messages)


class TestAgent:
    """Minimal TestAgent that forwards conversation to OpenAIService.

    This avoids LangChain agent executor complexity and ensures the
    OpenAI API receives properly formatted `messages` (which fixed the
    500 error complaining about missing `messages`).
    """

    def __init__(self, user_id):
        self.user_id = user_id

    def run_agent(self, messages):
        """
        Run the agent by calling OpenAIService.chat_completion with a
        properly constructed messages list. Dynamically selects the model
        based on user input. Records token usage with multiplier for advanced models.

        Args:
            messages: list of {'role','content'} dicts

        Returns:
            dict: {'response': str, 'model': str}
        """
        try:
            # Initialize OpenAI client with user settings if available
            service = OpenAIService(user_id=self.user_id)

            # Get the user's last message to determine model
            user_message = ""
            if messages:
                # Find the last user message
                for msg in reversed(messages):
                    if msg.get('role') == 'user':
                        user_message = msg.get('content', '')
                        break

            # Dynamically select model based on user message
            selected_model_obj = dynamic_model_selection(user_message)
            
            # Extract the model name and set it on the service
            selected_model_name = selected_model_obj.model_name
            service.model = selected_model_name
            
            print(f"[Test Agent] User message: '{user_message[:50]}...'")
            print(f"[Test Agent] Selected model: {selected_model_name}")

            # Ensure messages is a list and include a light system instruction
            prompt_messages = [
                {"role": "system", "content": "You are a helpful test agent. Answer concisely."}
            ]
            if messages:
                prompt_messages.extend(messages)

            # Call OpenAI chat completion with selected model
            response = service.chat_completion(messages=prompt_messages, stream=False)

            assistant_text = response.choices[0].message.content

            # Calculate token usage
            total_tokens = service.count_message_tokens(prompt_messages) + service.estimate_tokens(assistant_text)
            
            # Apply 5x multiplier for advanced models (not basic model)
            if selected_model_name != "gpt-3.5-turbo":
                total_tokens = total_tokens * 5
                print(f"[Test Agent] Applying 5x multiplier for advanced model: {total_tokens} tokens")
            else:
                print(f"[Test Agent] Using basic model: {total_tokens} tokens")
            
            # Record token usage
            service.record_token_usage(total_tokens)

            return {"response": assistant_text, "model": selected_model_name}

        except Exception as e:
            # Preserve original exception message for debugging
            raise Exception(f"Agent execution failed: {str(e)}")

