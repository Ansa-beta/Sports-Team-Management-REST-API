from rest_framework import serializers
from django.contrib.auth.models import User
from sportsapp.models import TeamDb,TeamMemberDb

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model=User
        fields=['id','username','email','password']
        read_only_fields=['id']
    def create(self,validated_data):
        return User.objects.create_user(**validated_data)

class TeamSerializer(serializers.ModelSerializer):
    owner_name=serializers.CharField(source='owner.username',read_only=True)
    class Meta:
        model=TeamDb
        fields='__all__'
        read_only_fields=['id','owner','created_at']


class TeamMemberSerializer(serializers.ModelSerializer):
    username=serializers.CharField(write_only=True)  #These are custom serializer fields
    player_name=serializers.CharField(source='player.username',read_only=True)
    team_name=serializers.CharField(source='team.team_name',read_only=True)
    owner_name=serializers.CharField(source='team.owner.username',read_only=True)
    sport=serializers.CharField(source='team.sport',read_only=True)

    class Meta:
        model=TeamMemberDb
        fields='__all__'
        read_only_fields=['id','joined_at','team','player']

    def validate_username(self,value):
        try:
            user=User.objects.get(username=value)
        except User.DoesNotExist:   # User.DoesNotExist is an exception type provided by Django's User model.
            raise serializers.ValidationError("This user is not registered...")
        team=self.context['team']
        if user==team.owner:
            raise serializers.ValidationError("Team owner cannot be added as a player!")
        if TeamMemberDb.objects.filter(player=user,team=team).exists():
            raise serializers.ValidationError("This user is already a team member")
        return value

    def create(self,validated_data):
        username=validated_data.pop('username')
        user=User.objects.get(username=username)
        team=self.context['team']
        return TeamMemberDb.objects.create(player=user,team=team)

    def update(self,instance,validated_data):
        username=validated_data.pop('username')
        user=User.objects.get(username=username)
        instance.player=user
        instance.save()
        return instance


        
