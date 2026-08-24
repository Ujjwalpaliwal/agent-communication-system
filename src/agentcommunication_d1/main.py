import asyncio
from typing import Optional
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.live import Live
from rich import box

from .communication.message_bus import MessageBus
from .communication.message import MessageType
from .agents.research_agent import ResearchAgent
from .agents.analysis_agent import AnalysisAgent
from .knowledge.knowledge_base import KnowledgeBase
from .utils.logger import get_logger
from .utils.config import AgentConfig

logger = get_logger(__name__)
console = Console()


class AgentSystem:
    """Main agent system coordinator"""
    
    def __init__(self, config: Optional[AgentConfig] = None):
        self.config = config or AgentConfig()
        self.message_bus = MessageBus()
        self.knowledge_base = KnowledgeBase(self.config.knowledge_storage_path)
        self.agents = {}
        self.running = False
        
    async def initialize(self):
        """Initialize the agent system"""
        console.print(Panel.fit("🚀 Initializing Agent System...", style="bold blue"))
        
        # Initialize message bus
        await self.message_bus.start()
        
        # Create and initialize agents
        if self.config.research_agent_enabled:
            research_agent = ResearchAgent(
                agent_id="research_agent_001",
                message_bus=self.message_bus,
                knowledge_base=self.knowledge_base,
                research_topics=self.config.research_topics
            )
            self.agents["research_agent_001"] = research_agent
            await research_agent.start()
            
        if self.config.analysis_agent_enabled:
            analysis_agent = AnalysisAgent(
                agent_id="analysis_agent_001",
                message_bus=self.message_bus,
                analysis_domains=self.config.analysis_domains
            )
            self.agents["analysis_agent_001"] = analysis_agent
            await analysis_agent.start()
            
        self.running = True
        console.print("[green]✓ All agents initialized successfully![/green]")
        
    async def run_demo(self):
        """Run a demonstration of agent communication"""
        console.print("\n[bold yellow]Running Agent Communication Demo...[/bold yellow]\n")
        
        # Demo 1: Research Agent Query
        console.print("[cyan]1. Research Agent Query[/cyan]")
        research_agent = self.agents.get("research_agent_001")
        if research_agent:
            response = await research_agent.send_message(
                content={
                    "question": "What are the latest trends in AI?",
                    "topic": "artificial intelligence"
                },
                receiver_id=research_agent.id,
                message_type=MessageType.QUERY
            )
            console.print(f"[green]✓ Research query sent. ID: {response.id}[/green]")
            await asyncio.sleep(1)
            
        # Demo 2: Analysis Agent Query
        console.print("\n[cyan]2. Analysis Agent Query[/cyan]")
        analysis_agent = self.agents.get("analysis_agent_001")
        if analysis_agent:
            response = await analysis_agent.send_message(
                content={
                    "type": "analysis",
                    "data": {
                        "dataset": "sample_data_001",
                        "parameters": {"depth": "detailed"}
                    }
                },
                receiver_id=analysis_agent.id,
                message_type=MessageType.QUERY
            )
            console.print(f"[green]✓ Analysis query sent. ID: {response.id}[/green]")
            await asyncio.sleep(1)
            
        # Demo 3: Agent-to-Agent Communication
        console.print("\n[cyan]3. Cross-Agent Communication[/cyan]")
        if research_agent and analysis_agent:
            # Research agent requests info from analysis agent
            message = await research_agent.send_message(
                content={
                    "requested_info": {
                        "type": "analysis_status"
                    }
                },
                receiver_id=analysis_agent.id,
                message_type=MessageType.REQUEST_INFO
            )
            console.print(f"[green]✓ Info request sent from Research to Analysis. ID: {message.id}[/green]")
            await asyncio.sleep(1)
            
        # Demo 4: Knowledge Sharing
        console.print("\n[cyan]4. Knowledge Sharing[/cyan]")
        if research_agent:
            # Share knowledge through broadcast
            await research_agent.send_message(
                content={
                    "broadcast_type": "knowledge_share",
                    "data": {
                        "topic": "AI Trends",
                        "information": {
                            "trend_1": "Multimodal AI",
                            "trend_2": "Efficient AI",
                            "trend_3": "Responsible AI"
                        }
                    }
                },
                message_type=MessageType.BROADCAST
            )
            console.print("[green]✓ Knowledge broadcast sent[/green]")
            await asyncio.sleep(1)
            
        # Display final status
        await self.display_system_status()
        
    async def display_system_status(self):
        """Display system status"""
        table = Table(title="📊 System Status", box=box.ROUNDED)
        table.add_column("Agent", style="cyan")
        table.add_column("Status", style="green")
        table.add_column("Messages Sent", justify="right")
        table.add_column("Messages Received", justify="right")
        table.add_column("Uptime (s)", justify="right")
        
        for agent_id, agent in self.agents.items():
            status = agent.get_status()
            table.add_row(
                agent_id,
                "🟢 Active" if status["is_active"] else "🔴 Inactive",
                str(status["messages_sent"]),
                str(status["messages_received"]),
                f"{status['uptime']:.1f}"
            )
            
        console.print("\n")
        console.print(table)
        
        # Display message bus stats
        console.print(f"\n[bold]Message Bus:[/bold] {len(self.message_bus.history)} total messages")
        console.print(f"[bold]Active Agents:[/bold] {len(self.message_bus.active_agents)}")
        
    async def shutdown(self):
        """Shutdown the agent system"""
        console.print("\n[bold red]Shutting down agent system...[/bold red]")
        self.running = False
        
        for agent_id, agent in self.agents.items():
            await agent.stop()
            console.print(f"[dim]Stopped {agent_id}[/dim]")
            
        await self.message_bus.stop()
        console.print("[green]✓ System shutdown complete[/green]")


@click.command()
@click.option('--config-file', '-c', help='Path to config file')
@click.option('--demo', is_flag=True, help='Run demo mode')
@click.option('--debug', is_flag=True, help='Enable debug mode')
def main(config_file: Optional[str], demo: bool, debug: bool):
    """Main entry point for the agent communication system"""
    
    console.print(Panel.fit("🤖 Multi-Agent Communication System", style="bold yellow"))
    
    # Load configuration
    config = AgentConfig()
    if config_file:
        # Load from file would go here
        pass
        
    if debug:
        config.debug = True
        
    # Create and run system
    system = AgentSystem(config)
    
    try:
        asyncio.run(run_system(system, demo))
    except KeyboardInterrupt:
        console.print("\n[bold yellow]Interrupt received, shutting down...[/bold yellow]")
    finally:
        asyncio.run(system.shutdown())
        

async def run_system(system: AgentSystem, demo: bool):
    """Run the agent system"""
    await system.initialize()
    
    if demo:
        await system.run_demo()
    else:
        console.print("[bold green]System running. Press Ctrl+C to stop.[/bold green]")
        try:
            # Keep running
            while True:
                await asyncio.sleep(1)
                if not system.running:
                    break
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()