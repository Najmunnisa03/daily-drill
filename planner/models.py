from django.db import models



# MODEL 1: A list of all possible subjects
class Subject(models.Model):
    name = models.CharField(max_length=100, help_text="e.g., Aptitude, DSA, Java")
    image_url = models.URLField(max_length=300, blank=True, null=True, help_text="Optional: URL to an image")

    def __str__(self):
        return self.name

# MODEL 2: The calendar schedule
class ScheduledDay(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True, help_text="The subject for this day. Leave blank for a holiday.")
    date = models.DateField(unique=True, help_text="A unique date for this entry.")
    is_test = models.BooleanField(default=False, help_text="Check if this day is a designated test day.")

    def __str__(self):
        if self.subject:
            return f"{self.date.strftime('%Y-%m-%d')}: {self.subject.name}"
        return f"{self.date.strftime('%Y-%m-%d')}: (Holiday/Empty)"
    


