#!/usr/bin/env python3
"""
Countdown Timer - Sends macOS notifications for upcoming events.
Designed to run daily via launchd.
"""

from datetime import datetime, date
import sys
import logging
import time

from UserNotifications import (
    UNUserNotificationCenter,
    UNMutableNotificationContent,
    UNTimeIntervalNotificationTrigger,
    UNNotificationRequest,
    UNNotificationSound,
    UNAuthorizationOptionAlert,
    UNAuthorizationOptionSound,
)

# Configure logging
logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(message)s")
logger = logging.getLogger(__name__)

# TODO: Modify these events with your actual dates
EVENTS = {
    "Checkpoint 11": datetime(2025, 11, 14).date(),
    "ACCT Debt 1 Video": datetime(2025, 11, 17).date(),
    "ACCT Debt 2 Video": datetime(2025, 11, 19).date(),
    "HW 10 ACCT": datetime(2025, 11, 21).date(),
    "ANTH Quiz 5": datetime(2025, 11, 19).date(),
    "Team Project Plan": datetime(2025, 11, 21).date(),
    "HW 5 FNCE": datetime(2025, 11, 23).date(),
    "Extra Credit Essay ANTH": datetime(2025, 12, 1).date(),
    "Propose Grade HCI": datetime(2025, 12, 12).date(),
    "Exam 3 PM": datetime(2025, 12, 4).date(),
    "PMP Quiz": datetime(2025, 12, 4).date(),
    "HW 11 ACCT": datetime(2025, 12, 5).date(),
    "Quiz 6 ANTH": datetime(2025, 12, 3).date(),
    "Final Exam ACCT": datetime(2025, 12, 8).date(),
    "Final Exam ACCT": datetime(2025, 12, 12).date(),
}

# Only notify if event is within this many days
NOTIFICATION_WINDOW_DAYS = 30


def send_notification(title: str, subtitle: str, body: str) -> None:
    """
    Send a native macOS notification.
    
    Args:
        title: Main notification title
        subtitle: Secondary heading (event name)
        body: Notification message body
    """
    center = UNUserNotificationCenter.currentNotificationCenter()
    
    # Create completion handler to log delivery
    def on_completion(error):
        if error is None:
            logger.info(f"Notification delivered: {subtitle}")
        else:
            logger.error(f"Failed to deliver notification: {error}")
    
    # Request user permission (no-op if already granted)
    center.requestAuthorizationWithOptions_completionHandler_(
        UNAuthorizationOptionAlert | UNAuthorizationOptionSound, None
    )

    # Build notification content
    content = UNMutableNotificationContent.alloc().init()
    content.setTitle_(title)
    content.setSubtitle_(subtitle)
    content.setBody_(body)
    content.setSound_(UNNotificationSound.defaultSound())

    # Create trigger (fires immediately)
    trigger = UNTimeIntervalNotificationTrigger.triggerWithTimeInterval_repeats_(1, False)
    
    # Create and schedule request with completion handler
    request = UNNotificationRequest.requestWithIdentifier_content_trigger_(
        f"countdown_{subtitle.replace(' ', '_')}", content, trigger
    )
    center.addNotificationRequest_withCompletionHandler_(request, on_completion)
    
    # Give the system time to process and display the notification
    time.sleep(0.5)


def check_events() -> None:
    """Check all events and build a single consolidated notification."""
    today = date.today()
    logger.info("Checking events...")

    upcoming_events = []
    
    for event_name, event_date in EVENTS.items():
        days_remaining = (event_date - today).days

        if 0 <= days_remaining <= NOTIFICATION_WINDOW_DAYS:
            # Format the message for this event
            if days_remaining == 0:
                message = f"{event_name}: TODAY!"
            elif days_remaining == 1:
                message = f"{event_name}: Tomorrow"
            else:
                message = f"{event_name}: {days_remaining} days"
            
            upcoming_events.append(message)
            logger.info(f"Added to notification: {message}")
        elif days_remaining < 0:
            logger.info(f"{event_name}: passed ({abs(days_remaining)} days ago)")
        else:
            logger.info(f"{event_name}: {days_remaining} days away (outside window)")

    # Send single consolidated notification if there are upcoming events
    if upcoming_events:
        body = "\n".join(upcoming_events)
        send_notification(
            title="College Countdown",
            subtitle="Upcoming Events",
            body=body,
        )
        logger.info("Consolidated notification sent")
    else:
        logger.info("No upcoming events within notification window")


if __name__ == "__main__":
    try:
        check_events()
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        sys.exit(1)