"""
AI Operations Assistant - Main Application
Entry point for the multi-agent system
Run with: python app.py
"""

import os
import asyncio
from dotenv import load_dotenv
from llm.llm_client import LLMClient
from agents.planner import PlannerAgent
from agents.executor import ExecutorAgent
from agents.verifier import VerifierAgent
from tools.github_tool import GitHubTool
from tools.weather_tool import WeatherTool

# Load environment variables
load_dotenv()


class AIOperationsAssistant:
    """Main orchestrator for the multi-agent AI Operations Assistant"""
    
    def __init__(self):
        """Initialize the AI Operations Assistant"""
        # Initialize LLM client
        self.llm = LLMClient()
        
        # Initialize tools
        self.tools = self._initialize_tools()
        
        # Initialize agents
        self.planner = PlannerAgent(self.llm, self.tools)
        self.executor = ExecutorAgent(self.llm, self.tools)
        self.verifier = VerifierAgent(self.llm)
        
        print("✓ AI Operations Assistant initialized")
        print(f"✓ Available tools: {', '.join(self.tools.keys())}\n")
    
    def _initialize_tools(self):
        """Initialize all available tools"""
        tools = {}
        
        # GitHub tool
        github_token = os.getenv("GITHUB_TOKEN")
        if github_token:
            tools["github"] = GitHubTool(github_token)
        else:
            print("⚠ GITHUB_TOKEN not found - GitHub tool disabled")
        
        # Weather tool
        weather_key = os.getenv("WEATHER_API_KEY")
        if weather_key:
            tools["weather"] = WeatherTool(weather_key)
        else:
            print("⚠ WEATHER_API_KEY not found - Weather tool disabled")
        
        return tools
    
    async def process_task(self, user_input: str):
        """
        Process a user task through the multi-agent pipeline
        
        Args:
            user_input: Natural language task description
        """
        print(f"\n{'='*70}")
        print(f"📋 TASK: {user_input}")
        print(f"{'='*70}\n")
        
        try:
            # Step 1: Planning
            print("🤔 PLANNER AGENT: Creating execution plan...")
            plan = await self.planner.create_plan(user_input)
            
            if not plan.get("success"):
                print(f"❌ Planning failed: {plan.get('error')}")
                return
            
            print(f"✓ Plan created with {len(plan['steps'])} steps")
            print(f"  Tools: {', '.join(plan['tools'])}\n")
            
            # Step 2: Execution
            print("⚙️  EXECUTOR AGENT: Executing plan...")
            result = await self.executor.execute_plan(plan)
            
            if not result.get("success"):
                print(f"⚠️  Execution had issues")
            else:
                print(f"✓ Execution completed\n")
            
            # Step 3: Verification
            print("🔍 VERIFIER AGENT: Validating results...")
            verification = await self.verifier.verify_result(user_input, plan, result)
            
            if verification.get("valid"):
                print("✓ Verification passed\n")
            else:
                print(f"⚠️  Verification found issues\n")
            
            # Display final result
            print(f"{'='*70}")
            print("📊 FINAL RESULT:")
            print(f"{'='*70}")
            
            if result.get("data"):
                self._display_result(result["data"])
            
            if result.get("errors"):
                print("\n⚠️  Errors:")
                for error in result["errors"]:
                    print(f"  - {error}")
            
            print(f"\n{'='*70}\n")
            
        except Exception as e:
            print(f"\n❌ Error: {str(e)}\n")
    
    def _display_result(self, data):
        """Display result data in a readable format"""
        if isinstance(data, dict):
            if "summary" in data:
                print(f"\n{data['summary']}")
            
            if "results" in data:
                print(f"\nResults:")
                self._print_dict(data["results"], indent=2)
            
            if "notes" in data and data["notes"]:
                print(f"\nNotes:")
                for note in data["notes"]:
                    if note:
                        print(f"  • {note}")
        else:
            print(data)
    
    def _print_dict(self, d, indent=0):
        """Recursively print dictionary with indentation"""
        for key, value in d.items():
            if isinstance(value, dict):
                print(f"{'  '*indent}{key}:")
                self._print_dict(value, indent+1)
            elif isinstance(value, list):
                print(f"{'  '*indent}{key}:")
                for item in value[:5]:  # Limit to 5 items
                    if isinstance(item, dict):
                        self._print_dict(item, indent+1)
                    else:
                        print(f"{'  '*(indent+1)}- {item}")
            else:
                print(f"{'  '*indent}{key}: {value}")


async def main():
    """Main function with example tasks"""
    
    # Check for required environment variables
    required_vars = ["ANTHROPIC_API_KEY"]
    missing = [v for v in required_vars if not os.getenv(v)]
    
    if missing:
        print("❌ Missing required environment variables:")
        for var in missing:
            print(f"   - {var}")
        print("\nPlease set them in your .env file")
        return
    
    # Initialize assistant
    assistant = AIOperationsAssistant()
    
    # Example tasks
    example_tasks = [
        "Search for trending Python repositories on GitHub with more than 1000 stars",
        "Get the current weather in London",
        "Find the latest releases from the repository 'anthropics/anthropic-sdk-python'"
    ]
    
    print("=" * 70)
    print("EXAMPLE TASKS")
    print("=" * 70)
    for i, task in enumerate(example_tasks, 1):
        print(f"{i}. {task}")
    print("=" * 70)
    
    # Run first example
    await assistant.process_task(example_tasks[0])
    
    # Interactive mode
    print("\n💡 TIP: You can also run specific tasks:")
    print("   python app.py 'your task here'")
    print("   Or edit app.py to change the example tasks\n")


if __name__ == "__main__":
    import sys
    
    # Check if task provided via command line
    if len(sys.argv) > 1:
        task = " ".join(sys.argv[1:])
        
        async def run_single_task():
            assistant = AIOperationsAssistant()
            await assistant.process_task(task)
        
        asyncio.run(run_single_task())
    else:
        # Run example tasks
        asyncio.run(main())