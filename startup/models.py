from django.db import models
from django.contrib.auth.models import User

class StartupIdea(models.Model):
    """
    Holds submission detail fields for a startup idea to be validated by the AI consultant.
    """
    VENTURE_TYPE_CHOICES = [
        ("software", "Software / Digital Product"),
        ("hardware", "Hardware / IoT / DeepTech"),
        ("physical", "Physical / Local Business"),
        ("hybrid", "Hybrid (Combination)"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='startup_ideas')
    name = models.CharField(max_length=255)
    description = models.TextField()
    industry = models.CharField(max_length=100)
    venture_type = models.CharField(
        max_length=20,
        choices=VENTURE_TYPE_CHOICES,
        default="software",
        help_text="Business area used to tailor validation criteria."
    )
    location_area = models.CharField(
        max_length=150,
        blank=True,
        default="",
        help_text="Optional neighborhood, city, or catchment area (especially for physical/hybrid businesses)."
    )
    target_country = models.CharField(max_length=100)
    estimated_budget = models.PositiveBigIntegerField(help_text="Estimated startup budget in USD/INR")
    problem_statement = models.TextField()
    target_audience = models.TextField()
    funding_requirement = models.PositiveBigIntegerField(help_text="Funding requirement if any in USD/INR")
    additional_notes = models.TextField(blank=True, help_text="Any additional guidelines for validation")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.industry})"

    class Meta:
        ordering = ['-created_at']
