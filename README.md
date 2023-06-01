# Auxilium

Auxilium is a student-led non-profit organization that seeks to promote education, and the TwoTogether project will be Auxilium's new main website.

## Features
- A login system (including admin page)
- Ability to add a bio and a profile picture
- Automated and efficient mentor-mentee pairing process
- Automated and efficient mentor volunteer hour logging

## Installation
Please see requirements.txt for the required packages and commands to install them.

## Future Improvements
- Make it so individual logged-in users can see their own pairing and volunteer hours (for mentors only)
- Improving Google Charts scales in statistics --> integer values and starting from zero
- In reporting page, if first input of a mentor's name is slightly off, the mentor's name will appear with the typo on the statistics report (although this is not the largest issue as it's quite easily to tell where a capital letter should go in a name)

## Support
Please contact contact@theauxilium.com if bugs or errors are encountered.
Please contact kennethchen2018@gmail.com for any personal inquiries or suggestions about the website.

## Sources


[3] “Django,” Django Project, https://docs.djangoproject.com/en/4.1/intro/tutorial01/ (accessed May 31, 2023). 

WHAT ABOUT SETTINGS FILE? https://www.geeksforgeeks.org/django-settings-file-step-by-step-explanation/ (include both here and in auxilium/settings folder?)

# Highlight File List (key files to look over)
auxilium/forms.py
auxilium/urls.py
auxilium/views.py

profiles/forms.py
profiles/models.py
profiles/views.py

templates/about.html
templates/base.html
template/home.html
template/pairing.html
template/programs.html
template/registration.html
template/report.html
template/resources.html