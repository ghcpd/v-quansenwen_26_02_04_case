"""
AWS Resources module for Instance Profile lookup.
"""
import json
import logging
import re
from collections.abc import Callable
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class AWSInstanceProfile:
    """Represents an AWS Instance Profile with its associated IAM role."""
    instance_profile_arn: str
    iam_role_arn: str | None = None

    @property
    def role_name(self) -> str | None:
        """Extract the role name from the IAM role ARN or instance profile ARN."""
        if self.iam_role_arn:
            arn = self.iam_role_arn
        else:
            arn = self.instance_profile_arn
        role_match = re.match(AWSResources.ROLE_NAME_REGEX, arn)
        if not role_match:
            logger.error(f"Role ARN is mismatched {self.iam_role_arn}")
            return None
        return role_match.group(1)


def _default_command_runner(command: str) -> tuple[int, str, str]:
    """Default command runner stub for testing."""
    return 0, "", ""


class AWSResources:
    """AWS Resources handler for instance profile and role operations."""
    
    ROLE_NAME_REGEX = r"arn:aws:iam::[0-9]+:(?:instance-profile|role)\/([a-zA-Z0-9+=,.@_-]*)$"

    def __init__(
        self, 
        profile: str, 
        command_runner: Callable[[str], tuple[int, str, str]] = _default_command_runner
    ):
        self._profile = profile
        self._command_runner = command_runner

    def _run_json_command(self, command: str):
        """Run a command and parse the JSON output."""
        code, output, error = self._command_runner(f"aws {command} --profile {self._profile} --output json")
        if code != 0:
            logger.error(error)
            return None
        if output == "":
            return {}
        return json.loads(output)

    def get_instance_profile_arn(self, instance_profile_name: str) -> str | None:
        """Get the ARN of an instance profile by name."""
        instance_profile = self._run_json_command(
            f"iam get-instance-profile --instance-profile-name {instance_profile_name}"
        )

        if not instance_profile:
            return None

        return instance_profile["InstanceProfile"]["Arn"]

    def get_instance_profile_role_arn(self, instance_profile_name: str) -> str | None:
        """
        Get the IAM role ARN attached to an instance profile.
        
        Queries AWS to retrieve the actual attached role information
        instead of relying on string manipulation.
        
        Args:
            instance_profile_name: Name of the instance profile
            
        Returns:
            The ARN of the attached role, or None if not found or no roles attached
        """
        instance_profile = self._run_json_command(
            f"iam get-instance-profile --instance-profile-name {instance_profile_name}"
        )

        if not instance_profile or "InstanceProfile" not in instance_profile:
            return None

        roles = instance_profile["InstanceProfile"].get("Roles", [])
        
        if not roles or len(roles) == 0:
            return None

        # Return the ARN of the first attached role
        return roles[0].get("Arn")
