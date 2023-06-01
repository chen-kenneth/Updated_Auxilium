"""
profiles/views
ICS4U
Kenneth Chen
June 2023
Description: Sets up views and handlers for profile pages. Handles HTTP requests and generates responses, also rendering HTML templates.
"""

import os, sys, shutil
from datetime import datetime
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse, HttpResponseRedirect
from django.utils.translation import gettext as _
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import generic


from . import forms
from . import models

class ShowProfile(LoginRequiredMixin, generic.TemplateView): 
    """
    Class-based view to show profile of logged-in user
    Inherits:
        LoginRequiredMixin: Makes sure user is logged in
        generic.TemplateView: Renders template
    Attr:
        template_name (str): a string representing the name of template being loaded
        http_method_names (list): a list with possible HTTP requests for template
    """
    template_name = 'profiles/show_profile.html'
    http_method_names = ['get']

    def get(self, request, *args, **kwargs):
        """
        Handle GET requests and renders profile template
        Args:
            request(HttpRequest): The HTTP request object
            *args
            **kwargs (dict): dictioonary of user profiles
        Returns:
            (HttpResponse)
        """
        try:
            slug = kwargs.get('slug') # slug refers to short label or identifier
            if slug: # If slug exists, retrieve corresponding Profile object
                profile = get_object_or_404(models.Profile, slug=slug)
                user = profile.user
            else: # If no slug exists, current user's profile is being requested
                user = request.user

            if user == request.user:
                kwargs['editable'] = True

            kwargs['show_user'] = user
            return super(ShowProfile, self).get(request, *args, **kwargs)
        except: # Redirect to homepage if error occurs
            messages.error(request, f'Show profile error - {sys.exc_info()}')
            return redirect('home')


class EditProfile(LoginRequiredMixin, generic.TemplateView): # Allows logged-in users to edit their profile
    """
    Class-based view to show profile of logged-in user
    Inherits:
        LoginRequiredMixin: Makes sure user is logged in
        generic.TemplateView: Renders template
    Attr:
        template_name (str): a string representing the name of template being loaded
        http_method_names (list): a list with possible HTTP requests for template
    """
    template_name = 'profiles/edit_profile.html' 
    http_method_names = ['get', 'post']

    def get(self, request, *args, **kwargs): #Handles GET HTTP request
        try:
            user = request.user
            if 'user_form' not in kwargs:
                kwargs['user_form'] = forms.UserForm(instance=user)
            if 'profile_form' not in kwargs:
                kwargs['profile_form'] = forms.ProfileForm(instance=user.profile)
            
            return super(EditProfile, self).get(request, *args, **kwargs)
        except: # Redirect to homepage if error occurs
            messages.error(request, f'Show edit profile error - {sys.exc_info()}')
            return redirect('home')

    def post(self, request, *args, **kwargs):
        try:
            user = request.user
            user_form = forms.UserForm(request.POST, instance=user)
            profile_form = forms.ProfileForm(request.POST, request.FILES, instance=user.profile)

            if not (user_form.is_valid() and profile_form.is_valid()):
                if (user_form.errors):
                    message = 'Username: {}'.format(user_form.errors.get_json_data()['username'][0]['message'])
                elif (profile_form.errors):
                    message = _('Upload unsupported image. Supported image file format: *.png, *.jpg, *.jpeg, *.bmp *.gif.')

                messages.error(request, message)
                user_form = forms.UserForm(instance=user)
                profile_form = forms.ProfileForm(instance=user.profile)
                return super(EditProfile, self).get(request, user_form=user_form, profile_form=profile_form)
            
            user_form.save()
            profile = profile_form.save(commit=False)

            profile.user = user
            profile.save()  

            if not profile.picture:
                try:
                    shutil.rmtree(os.path.join(settings.MEDIA_ROOT, 'users/{}/'.format(user.profile.slug)))
                except:
                    pass

            messages.success(request, _('Profile details saved!'))
            return HttpResponseRedirect(reverse_lazy('profiles:show_self'))        
        except:
            messages.error(request, f'Post edit profile error - {sys.exc_info()}')
            return redirect('home')