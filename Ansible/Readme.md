# ! Ansible only work in Linux

# Ansible for Auxilium Project
ansible-playbook -i inventries/aws playbooks/oci-auxilium.yml 


# Quick start
Install all dependencies:
    pip install -r requirements.txt

Run migrations:
    # Update database change scripts
    python manage.py makemigrations

    # Update database change
    python manage.py migrate

    # Run local debug
    export DJANGO_ENVIRONMENT="VirtualMachine"

    # Full log from systemctl status service?
    journalctl -u daphne
    journalctl -u daphne -b     # See only log messages for the current boot