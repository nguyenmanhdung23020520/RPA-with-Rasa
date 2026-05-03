from typing import Any, Dict, List, Text

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher


class ActionCreateAutomationJob(Action):
    def name(self) -> Text:
        return "action_create_automation_job"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        intent_name = tracker.latest_message.get("intent", {}).get("name", "unknown")

        dispatcher.utter_message(
            text=(
                f"Demo placeholder: received {intent_name}. "
                "The real Automation Gateway is not called yet."
            )
        )

        return []

