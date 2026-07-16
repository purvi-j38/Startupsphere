from django.db import models
from django.contrib.auth.models import User

class StartupIdea(models.Model):
    """
    Holds submission detail fields for a startup idea to be validated by the AI consultant.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='startup_ideas')
    name = models.CharField(max_length=255)
    description = models.TextField()
    industry = models.CharField(max_length=100)
    target_country = models.CharField(max_length=100)
    estimated_budget = models.PositiveIntegerField(help_text="Estimated startup budget in USD/INR")
    problem_statement = models.TextField()
    target_audience = models.TextField()
    funding_requirement = models.PositiveIntegerField(help_text="Funding requirement if any in USD/INR")
    additional_notes = models.TextField(blank=True, help_text="Any additional guidelines for validation")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.industry})"

    class Meta:
        ordering = ['-created_at']
