"""
Goals & Funding Agent using AutoGen Framework
Purpose: Map surplus to goals, track progress.
Outputs: goal_progress[], allocation_plan_monthly
"""
import json
import logging
from typing import Dict, Any, List
from autogen import ConversableAgent
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GoalsFundingAgent(ConversableAgent):
    def __init__(self, entities: Dict[str, Any], financial_snapshot: Dict[str, Any], cash_flow: Dict[str, Any]):
        super().__init__(
            name="GoalsFundingAgent",
            system_message=config.AGENT_CONFIGS["goals_funding"]["system_message"],
            llm_config=config.AGENT_CONFIGS["goals_funding"]["llm_config"],
            **config.SYSTEM_CONFIG
        )
        self.entities = entities
        self.financial_snapshot = financial_snapshot
        self.cash_flow = cash_flow
        self.goals_analysis = {}

    def analyze_goals_and_funding(self) -> Dict[str, Any]:
        """
        Analyze financial goals and create funding strategies
        Returns: Complete goals analysis with funding plan
        """
        try:
            logger.info("Starting goals and funding analysis...")
            
            # Extract goals and financial data
            goals = self.entities.get('goals', [])
            accounts = self.entities.get('accounts', [])
            
            # Analyze goal progress
            goal_progress = self._analyze_goal_progress(goals, accounts)
            
            # Generate funding priorities
            funding_priorities = self._generate_funding_priorities(goal_progress)
            
            # Create monthly allocation plan
            monthly_allocation_plan = self._create_monthly_allocation_plan(
                goal_progress, funding_priorities
            )
            
            # Build goals analysis
            self.goals_analysis = {
                "goal_progress": goal_progress,
                "funding_priorities": funding_priorities,
                "monthly_allocation_plan": monthly_allocation_plan,
                "funding_strategies": self._generate_funding_strategies(goal_progress),
                "overall_metrics": self._calculate_overall_goal_metrics(goal_progress)
            }
            
            logger.info("Goals and funding analysis completed successfully")
            return self.goals_analysis
            
        except Exception as e:
            logger.error(f"Error during goals and funding analysis: {str(e)}")
            raise

    def _analyze_goal_progress(self, goals: List[Dict], accounts: List[Dict]) -> List[Dict[str, Any]]:
        """Analyze progress towards each financial goal"""
        goal_progress = []
        
        for goal in goals:
            goal_name = goal.get('goals__name', '')
            target_amount = goal.get('goals__target_amount_future', 0)
            target_date = goal.get('goals__target_date', '')
            priority = goal.get('goals__priority', 0)
            
            # Calculate current progress based on goal type
            current_progress = self._calculate_current_progress(goal_name, goal, accounts)
            
            # Calculate completion percentage
            completion_percentage = (current_progress / target_amount) if target_amount > 0 else 0
            
            # Calculate time remaining
            time_remaining = self._calculate_time_remaining(target_date)
            
            # Calculate required monthly contribution
            required_monthly = self._calculate_required_monthly_contribution(
                current_progress, target_amount, time_remaining
            )
            
            goal_info = {
                "goal_id": goal.get('goals__goal_id', ''),
                "name": goal_name,
                "target_amount": target_amount,
                "current_progress": current_progress,
                "completion_percentage": completion_percentage,
                "target_date": target_date,
                "time_remaining_months": time_remaining,
                "priority": priority,
                "required_monthly_contribution": required_monthly,
                "funding_sources": goal.get('goals__funding_sources', []),
                "assumptions": goal.get('goals__assumptions', {}),
                "status": self._determine_goal_status(completion_percentage, time_remaining)
            }
            
            goal_progress.append(goal_info)
        
        return goal_progress

    def _calculate_current_progress(self, goal_name: str, goal: Dict, accounts: List[Dict]) -> float:
        """Calculate current progress towards a specific goal"""
        goal_name_lower = goal_name.lower()
        
        if 'emergency' in goal_name_lower:
            # Emergency fund = cash balances
            return self._sum_cash_balances(accounts)
        
        elif 'retirement' in goal_name_lower:
            # Retirement = retirement account balances
            return self._sum_retirement_balances(accounts)
        
        elif 'college' in goal_name_lower or '529' in goal_name_lower:
            # College = 529 plan balances
            return self._sum_529_balances(accounts)
        
        elif 'renovation' in goal_name_lower or 'home' in goal_name_lower:
            # Home renovation = earmarked savings
            return self._sum_earmarked_savings(accounts, goal_name)
        
        elif 'travel' in goal_name_lower:
            # Travel = travel fund balances
            return self._sum_travel_fund_balances(accounts)
        
        else:
            # Default: look for specific account types or use general savings
            return self._sum_general_savings(accounts, goal_name)

    def _sum_cash_balances(self, accounts: List[Dict]) -> float:
        """Sum cash and checking account balances"""
        cash_total = 0
        for account in accounts:
            account_type = account.get('accounts__type', '')
            if account_type in ['checking', 'savings', 'high_yield_savings']:
                cash_total += account.get('accounts__balance', 0)
        return cash_total

    def _sum_retirement_balances(self, accounts: List[Dict]) -> float:
        """Sum retirement account balances"""
        retirement_total = 0
        for account in accounts:
            account_type = account.get('accounts__type', '')
            if account_type in ['401k', 'roth', 'traditional_ira', 'sep_ira']:
                retirement_total += account.get('accounts__balance', 0)
        return retirement_total

    def _sum_529_balances(self, accounts: List[Dict]) -> float:
        """Sum 529 plan balances"""
        total_529 = 0
        for account in accounts:
            account_type = account.get('accounts__type', '')
            if account_type == '529':
                total_529 += account.get('accounts__balance', 0)
        return total_529

    def _sum_earmarked_savings(self, accounts: List[Dict], goal_name: str) -> float:
        """Sum earmarked savings for specific goals"""
        # This would typically come from account names or descriptions
        # For now, return 0 as placeholder
        return 0

    def _sum_travel_fund_balances(self, accounts: List[Dict]) -> float:
        """Sum travel fund balances"""
        # This would typically come from account names or descriptions
        # For now, return 0 as placeholder
        return 0

    def _sum_general_savings(self, accounts: List[Dict], goal_name: str) -> float:
        """Sum general savings that could be allocated to goals"""
        # Use taxable account balances as general savings
        taxable_total = 0
        for account in accounts:
            account_type = account.get('accounts__type', '')
            if account_type == 'taxable':
                taxable_total += account.get('accounts__balance', 0)
        return taxable_total

    def _calculate_time_remaining(self, target_date: str) -> int:
        """Calculate time remaining until goal target date in months"""
        if not target_date:
            return 120  # Default to 10 years if no date specified
        
        try:
            from datetime import datetime
            target = datetime.strptime(target_date, '%Y-%m-%d')
            current = datetime.now()
            months_remaining = (target.year - current.year) * 12 + (target.month - current.month)
            return max(months_remaining, 1)  # Minimum 1 month
        except:
            return 120  # Default to 10 years if date parsing fails

    def _calculate_required_monthly_contribution(self, current_progress: float, 
                                               target_amount: float, 
                                               time_remaining: int) -> float:
        """Calculate required monthly contribution to reach goal"""
        if time_remaining <= 0 or target_amount <= current_progress:
            return 0
        
        remaining_amount = target_amount - current_progress
        
        # Simple calculation: remaining amount / time remaining
        # More sophisticated version would include expected returns
        monthly_contribution = remaining_amount / time_remaining
        
        return monthly_contribution

    def _determine_goal_status(self, completion_percentage: float, time_remaining: int) -> str:
        """Determine the status of a goal"""
        if completion_percentage >= 1.0:
            return "completed"
        elif completion_percentage >= 0.75:
            return "on_track"
        elif completion_percentage >= 0.50:
            return "moderate_progress"
        elif completion_percentage >= 0.25:
            return "early_stages"
        else:
            return "not_started"

    def _generate_funding_priorities(self, goal_progress: List[Dict]) -> List[Dict[str, Any]]:
        """Generate funding priorities based on goal analysis"""
        # Sort goals by priority and urgency
        prioritized_goals = []
        
        for goal in goal_progress:
            # Calculate urgency score based on time remaining and completion
            urgency_score = self._calculate_urgency_score(goal)
            
            priority_info = {
                "goal_id": goal['goal_id'],
                "name": goal['name'],
                "priority": goal['priority'],
                "urgency_score": urgency_score,
                "completion_percentage": goal['completion_percentage'],
                "time_remaining_months": goal['time_remaining_months'],
                "required_monthly": goal['required_monthly_contribution'],
                "funding_order": 0  # Will be set below
            }
            
            prioritized_goals.append(priority_info)
        
        # Sort by urgency score (descending) and then by priority
        prioritized_goals.sort(key=lambda x: (x['urgency_score'], -x['priority']), reverse=True)
        
        # Assign funding order
        for i, goal in enumerate(prioritized_goals):
            goal['funding_order'] = i + 1
        
        return prioritized_goals

    def _calculate_urgency_score(self, goal: Dict) -> float:
        """Calculate urgency score for a goal"""
        # Base urgency on time remaining and completion percentage
        time_factor = max(120 - goal['time_remaining_months'], 0) / 120  # Higher score for shorter time
        completion_factor = 1 - goal['completion_percentage']  # Higher score for less complete
        
        # Weighted combination
        urgency_score = (time_factor * 0.6) + (completion_factor * 0.4)
        
        return urgency_score

    def _create_monthly_allocation_plan(self, goal_progress: List[Dict], 
                                      funding_priorities: List[Dict]) -> Dict[str, Any]:
        """Create monthly allocation plan for goals"""
        # Get monthly surplus from cash flow analysis
        monthly_surplus = self.cash_flow.get('cash_flow_analysis', {}).get('net_monthly_cashflow', 0)
        
        # Allocate surplus to goals based on priorities
        allocation_plan = {
            "total_monthly_surplus": monthly_surplus,
            "allocated_amount": 0,
            "remaining_surplus": monthly_surplus,
            "goal_allocations": [],
            "funding_strategy": "priority_based"
        }
        
        total_allocated = 0
        
        # Allocate to goals in priority order
        for priority_goal in funding_priorities:
            goal_id = priority_goal['goal_id']
            goal_name = priority_goal['name']
            required_monthly = priority_goal['required_monthly']
            
            # Find corresponding goal details
            goal_details = next((g for g in goal_progress if g['goal_id'] == goal_id), None)
            if not goal_details:
                continue
            
            # Calculate allocation amount
            if required_monthly > 0:
                # Allocate either required amount or remaining surplus, whichever is smaller
                allocation_amount = min(required_monthly, monthly_surplus - total_allocated)
                
                if allocation_amount > 0:
                    goal_allocation = {
                        "goal_id": goal_id,
                        "goal_name": goal_name,
                        "required_monthly": required_monthly,
                        "allocated_monthly": allocation_amount,
                        "funding_order": priority_goal['funding_order'],
                        "completion_percentage": goal_details['completion_percentage']
                    }
                    
                    allocation_plan["goal_allocations"].append(goal_allocation)
                    total_allocated += allocation_amount
                    
                    # Stop if we've allocated all surplus
                    if total_allocated >= monthly_surplus:
                        break
        
        allocation_plan["allocated_amount"] = total_allocated
        allocation_plan["remaining_surplus"] = monthly_surplus - total_allocated
        
        return allocation_plan

    def _generate_funding_strategies(self, goal_progress: List[Dict]) -> List[str]:
        """Generate funding strategies for goals"""
        strategies = []
        
        # Emergency fund strategy
        emergency_goals = [g for g in goal_progress if 'emergency' in g['name'].lower()]
        if emergency_goals:
            emergency_goal = emergency_goals[0]
            if emergency_goal['completion_percentage'] < 1.0:
                strategies.append(f"Prioritize emergency fund completion (currently {emergency_goal['completion_percentage']:.1%})")
        
        # Retirement strategy
        retirement_goals = [g for g in goal_progress if 'retirement' in g['name'].lower()]
        if retirement_goals:
            retirement_goal = retirement_goals[0]
            if retirement_goal['completion_percentage'] < 0.5:
                strategies.append("Increase retirement contributions to maximize tax advantages")
        
        # College funding strategy
        college_goals = [g for g in goal_progress if 'college' in g['name'].lower()]
        if college_goals:
            college_goal = college_goals[0]
            if college_goal['time_remaining_months'] < 60:  # Less than 5 years
                strategies.append("Accelerate college funding as target date approaches")
        
        # General strategies
        if any(g['completion_percentage'] < 0.25 for g in goal_progress):
            strategies.append("Focus on establishing foundation for long-term goals")
        
        if any(g['time_remaining_months'] < 24 for g in goal_progress):
            strategies.append("Prioritize short-term goals to avoid missed deadlines")
        
        return strategies

    def _calculate_overall_goal_metrics(self, goal_progress: List[Dict]) -> Dict[str, Any]:
        """Calculate overall metrics for all goals"""
        total_goals = len(goal_progress)
        completed_goals = len([g for g in goal_progress if g['status'] == 'completed'])
        on_track_goals = len([g for g in goal_progress if g['status'] in ['on_track', 'moderate_progress']])
        
        total_target_amount = sum(g['target_amount'] for g in goal_progress)
        total_current_progress = sum(g['current_progress'] for g in goal_progress)
        overall_completion = total_current_progress / total_target_amount if total_target_amount > 0 else 0
        
        return {
            "total_goals": total_goals,
            "completed_goals": completed_goals,
            "on_track_goals": on_track_goals,
            "total_target_amount": total_target_amount,
            "total_current_progress": total_current_progress,
            "overall_completion_percentage": overall_completion,
            "average_completion_percentage": sum(g['completion_percentage'] for g in goal_progress) / total_goals if total_goals > 0 else 0
        }

    def get_goals_summary(self) -> str:
        """Return a human-readable goals summary"""
        summary = f"""
        Goals & Funding Analysis Summary:
        
        GOAL PROGRESS:
        """
        
        goal_progress = self.goals_analysis.get('goal_progress', [])
        for goal in goal_progress:
            summary += f"""
        {goal['name']}:
          Target: ${goal['target_amount']:,.2f}
          Current: ${goal['current_progress']:,.2f} ({goal['completion_percentage']:.1%})
          Time Remaining: {goal['time_remaining_months']} months
          Required Monthly: ${goal['required_monthly_contribution']:,.2f}
          Status: {goal['status']}
        """
        
        summary += f"""
        
        FUNDING PRIORITIES:
        """
        
        funding_priorities = self.goals_analysis.get('funding_priorities', [])
        for priority in funding_priorities[:5]:  # Show top 5
            summary += f"  {priority['funding_order']}. {priority['name']} - Urgency: {priority['urgency_score']:.2f}\n"
        
        summary += f"""
        
        MONTHLY ALLOCATION PLAN:
        Total Monthly Surplus: ${self.goals_analysis.get('monthly_allocation_plan', {}).get('total_monthly_surplus', 0):,.2f}
        Allocated Amount: ${self.goals_analysis.get('monthly_allocation_plan', {}).get('allocated_amount', 0):,.2f}
        Remaining Surplus: ${self.goals_analysis.get('monthly_allocation_plan', {}).get('remaining_surplus', 0):,.2f}
        
        OVERALL METRICS:
        Total Goals: {self.goals_analysis.get('overall_metrics', {}).get('total_goals', 0)}
        Completed Goals: {self.goals_analysis.get('overall_metrics', {}).get('completed_goals', 0)}
        Overall Completion: {self.goals_analysis.get('overall_metrics', {}).get('overall_completion_percentage', 0):.1%}
        """
        
        return summary

if __name__ == "__main__":
    import sys
    import json
    
    # Load entities, financial snapshot, and cash flow from JSON
    entities_path = sys.argv[1] if len(sys.argv) > 1 else f"{config.OUTPUT_DIR}/entity_extraction_output.json"
    snapshot_path = sys.argv[2] if len(sys.argv) > 2 else f"{config.OUTPUT_DIR}/financial_snapshot_output.json"
    cashflow_path = sys.argv[3] if len(sys.argv) > 3 else f"{config.OUTPUT_DIR}/cash_flow_output.json"
    
    with open(entities_path, "r") as f:
        entities = json.load(f)
    
    with open(snapshot_path, "r") as f:
        snapshot_data = json.load(f)
        financial_snapshot = snapshot_data.get("snapshot", {})
    
    with open(cashflow_path, "r") as f:
        cashflow_data = json.load(f)
        cash_flow = cashflow_data
    
    agent = GoalsFundingAgent(entities, financial_snapshot, cash_flow)
    goals_analysis = agent.analyze_goals_and_funding()
    
    # Save outputs
    with open(f"{config.OUTPUT_DIR}/goals_funding_output.json", "w") as f:
        json.dump(goals_analysis, f, indent=2)
    
    print(agent.get_goals_summary())
    print(f"Goals and funding analysis output saved to {config.OUTPUT_DIR}/goals_funding_output.json")
