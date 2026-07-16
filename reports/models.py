from django.db import models
from django.contrib.auth.models import User
from analysis.models import StartupAnalysis

class SavedReport(models.Model):
    """
    Allows users to save and bookmark specific startup reports for quick dashboard access.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_reports')
    startup_analysis = models.ForeignKey(StartupAnalysis, on_delete=models.CASCADE, related_name='saved_by_users')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'startup_analysis')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} saved {self.startup_analysis.startup_idea.name}"
