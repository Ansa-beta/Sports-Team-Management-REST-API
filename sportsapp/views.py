from django.shortcuts import render,get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from sportsapp.serializers import UserSerializer,TeamSerializer,TeamMemberSerializer
from django.contrib.auth.models import User
from sportsapp.models import TeamDb,TeamMemberDb
from rest_framework import authentication,permissions
from rest_framework.exceptions import PermissionDenied
from rest_framework_simplejwt.tokens import RefreshToken

class SignUpView(APIView):
    def post(self,request):
        form_data=request.data
        serializer_instance=UserSerializer(data=form_data)
        if serializer_instance.is_valid():
            serializer_instance.save()
            return Response(data={
                "Message":"Registered successfully..."
            })
        else:
            return Response(data=serializer_instance.errors)
    
    def get(self,request):
        qs=User.objects.all()
        serializer_instance=UserSerializer(qs,many=True)
        return Response(data=serializer_instance.data)



class TeamListCreateView(APIView):
    permission_classes=[permissions.IsAuthenticated]
    def get(self,request,sport=None):
        if sport:
            qs=TeamDb.objects.filter(sport=sport)
        else:  #or if sport is None:
            qs=TeamDb.objects.all()
        serializer_instance=TeamSerializer(qs,many=True)
        return Response(data=serializer_instance.data)

    def post(self,request):
        form_data=request.data
        serializer_instance=TeamSerializer(data=form_data)
        serializer_instance.is_valid(raise_exception=True)
        serializer_instance.save(owner=request.user)
        return Response(data={
                "Message":"Sports team created successfully...",
                "Your team details":serializer_instance.data
            })
       

class TeamRetrieveUpdateDeleteView(APIView):
    permission_classes=[permissions.IsAuthenticated]
    def get(self,request,pk):
        team_obj=get_object_or_404(TeamDb,id=pk)
        serializer_instance=TeamSerializer(team_obj)
        return Response(data=serializer_instance.data)
    
    def put(self,request,pk):
        team_obj=get_object_or_404(TeamDb,id=pk)
        if team_obj.owner!=request.user:
            raise PermissionDenied("Only team owner can update this team details..")
        form_data=request.data
        serializer_instance=TeamSerializer(data=form_data,instance=team_obj)  
        serializer_instance.is_valid(raise_exception=True)
        serializer_instance.save()
        return Response(data={
                "Message":"Updated successfully..",
                "Updated details":serializer_instance.data
                })
    
    def delete(self,request,pk):
        team_obj=get_object_or_404(TeamDb,id=pk)
        if team_obj.owner!=request.user:
            raise PermissionDenied("Only team owner can delete this team details..")
        team_obj.delete()
        return Response(data={
            "Message":"Deleted successfully.."
        })


# Owner adding Team members
class TeamMemberListCreateView(APIView):
    permission_classes=[permissions.IsAuthenticated]
    def get(self,request,team_id):
        team_obj=get_object_or_404(TeamDb,id=team_id)
        players=TeamMemberDb.objects.filter(team=team_obj) #players is a QuerySet containing multiple TeamMemberDb records. You cannot access .player directly on that QuerySet like this to check membership.
        is_owner=team_obj.owner==request.user
        is_player=TeamMemberDb.objects.filter(team=team_obj,player=request.user).exists()
        if not (is_owner or is_player):
            raise PermissionDenied("Only team owner or players can access the team members...")
        serializer_instance=TeamMemberSerializer(players,many=True)
        return Response(data=serializer_instance.data)


    def post(self,request,team_id):
        team_obj=get_object_or_404(TeamDb,id=team_id)
        if team_obj.owner!=request.user:
            raise PermissionDenied("Only owner can add the team members...")
        form_data=request.data
        serializer_instance=TeamMemberSerializer(data=form_data,context={'team':team_obj}) 
# context is the name of a DRF serializer parameter used to pass extra information from the view to the serializer.
        if serializer_instance.is_valid():
            serializer_instance.save()
            return Response(data=serializer_instance.data)
        else:
            return Response(data=serializer_instance.errors)


# Self-Join Team
class JoinTeamView(APIView):
    permission_classes=[permissions.IsAuthenticated]
    def post(self,request,team_id):
        team_obj=get_object_or_404(TeamDb,id=team_id)
        serializer_instance=TeamMemberSerializer(data={'username':request.user.username},context={'team':team_obj})
        serializer_instance.is_valid(raise_exception=True)
        serializer_instance.save()
        return Response(data={
            "Message":"Joined the team successfully...",
            "Details":serializer_instance.data
        })
            


class TeamMemberRetriveUpdateDeleteView(APIView):
    permission_classes=[permissions.IsAuthenticated]
    def get(self,request,team_id,pk):
        team_obj=get_object_or_404(TeamDb,id=team_id)
        player_obj=get_object_or_404(TeamMemberDb,id=pk,team=team_obj)
        is_owner=team_obj.owner==request.user
        is_player=TeamMemberDb.objects.filter(team=team_obj,player=request.user).exists()
        if not(is_owner or is_player):
            raise PermissionDenied("Only team owner or players can access the team members...")
        serializer_instance=TeamMemberSerializer(player_obj)
        return Response(data=serializer_instance.data)

    def put(self,request,team_id,pk):
        team_obj=get_object_or_404(TeamDb,id=team_id)
        player_obj=get_object_or_404(TeamMemberDb,id=pk,team=team_obj)
        if team_obj.owner!=request.user:
            raise PermissionDenied("Only owner can update the team members...")
        form_data=request.data
        serializer_instance=TeamMemberSerializer(data=form_data,instance=player_obj,context={'team':team_obj})
        serializer_instance.is_valid(raise_exception=True)
        serializer_instance.save()
        return Response(data={
            "Message":"Updated successfully...",
            "Details":serializer_instance.data
        })
        # If no instance provided, save() calls create(validated_data)
        # If Existing instance provided, save() calls update(instance, validated_data)
    
    def delete(self,request,team_id,pk):
        team_obj=get_object_or_404(TeamDb,id=team_id)
        player_obj=get_object_or_404(TeamMemberDb,id=pk,team=team_obj)
        if team_obj.owner!=request.user:
            raise PermissionDenied("Only owner can delete the team members...")
        player_obj.delete()
        return Response(data={
            "Message":"Deleted successfully..."
        })

class TeamLeavingView(APIView):
    permission_classes=[permissions.IsAuthenticated]
    def delete(self,request,team_id):
        team_obj=get_object_or_404(TeamDb,id=team_id)
        member_obj=get_object_or_404(TeamMemberDb,team=team_obj,player=request.user)
        member_obj.delete()
        return Response(data={
            "Message":"You have left the team successfully..."
        })


class LogOutView(APIView):
    permission_classes=[permissions.IsAuthenticated]
    def post(self,request):
        try:
            refresh_token=request.data.get('refresh')
            token=RefreshToken(refresh_token)
            token.blacklist()
            return Response(data={
                "Message":"Logout Successfully.."
            })
        except Exception:
            return Response({
                "Error":"Invalid Refresh Token"
            })





        



