from django.db import models
from django.contrib.auth.models import User 

class TeamDb(models.Model):
    team_name=models.CharField(max_length=100)

    SPORTS=[
        ('football','Football'),
        ('cricket','Cricket'),
        ('basketball','Basketball'),
        ('volleyball','Volleyball'),
        ('badminton','Badminton')
    ]
    sport=models.CharField(max_length=100,choices=SPORTS)
    description=models.TextField()
    owner=models.ForeignKey(User,on_delete=models.CASCADE)
    created_at=models.DateTimeField(auto_now_add=True)
    team_capacity=models.PositiveIntegerField()

    def __str__(self):
        return self.team_name

class TeamMemberDb(models.Model):
    team=models.ForeignKey(TeamDb,on_delete=models.CASCADE)
    player=models.ForeignKey(User,on_delete=models.CASCADE)
    joined_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints=[
            models.UniqueConstraint(fields=['team','player'],name='unique_team_player')
        ]

    def __str__(self):
        return f"{self.player.username}-{self.team.team_name}"
