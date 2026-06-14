from sqlalchemy.orm import Session
from backend.database.models import UserProfile
from typing import List

class GamificationEngine:
    """Handles awarding XP and Badges to users based on causal trading activities."""
    
    BADGE_CRITERIA = {
        "Causal Detective": {"description": "Identify first true causal relationship.", "xp_reward": 100},
        "Confounder Hunter": {"description": "Find and adjust for 10 confounders.", "xp_reward": 250},
        "IV Maestro": {"description": "Successfully implement an instrumental variable.", "xp_reward": 300},
        "DAG Master": {"description": "Construct a complex causal graph (DAG).", "xp_reward": 150},
        "Effect Estimator": {"description": "Accurately estimate treatment effects.", "xp_reward": 200},
        "Sensitivity Analyst": {"description": "Pass rigorous robustness tests.", "xp_reward": 400},
        "Causal Trader": {"description": "Deploy profitable causal strategy (Sharpe > 1.0).", "xp_reward": 500}
    }

    def __init__(self, db: Session, user_id: int):
        self.db = db
        self.user = self.db.query(UserProfile).filter(UserProfile.id == user_id).first()
        if not self.user:
            raise ValueError(f"User {user_id} not found.")

    def award_xp(self, amount: int) -> int:
        """Award XP to the user."""
        self.user.xp += amount
        self.db.commit()
        self.db.refresh(self.user)
        return self.user.xp

    def award_badge(self, badge_name: str) -> bool:
        """Award a specific badge to the user if they don't already have it."""
        if badge_name not in self.BADGE_CRITERIA:
            raise ValueError(f"Badge {badge_name} does not exist.")
            
        current_badges = self.user.badges if self.user.badges else []
        
        if badge_name not in current_badges:
            # Add badge and give XP reward
            current_badges.append(badge_name)
            self.user.badges = current_badges # Needs reassignment for SQLAlchemy JSON types to detect change sometimes
            
            xp_reward = self.BADGE_CRITERIA[badge_name]["xp_reward"]
            self.award_xp(xp_reward)
            
            return True
            
        return False
        
    def evaluate_strategy_performance(self, sharpe_ratio: float, passed_robustness: bool):
        """Evaluate a backtested strategy to award gamification elements."""
        rewards = []
        if passed_robustness:
            awarded = self.award_badge("Sensitivity Analyst")
            if awarded:
                rewards.append("Sensitivity Analyst Badge unlocked!")
                
        if sharpe_ratio > 1.0:
            awarded = self.award_badge("Causal Trader")
            if awarded:
                rewards.append("Causal Trader Badge unlocked!")
                
        return rewards
