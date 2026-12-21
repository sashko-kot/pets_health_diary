from django.db import migrations, models
import django.contrib.auth.models
import django.contrib.auth.validators
import django.utils.timezone

class Migration(migrations.Migration):
    initial = True
    dependencies = [('auth', '0012_alter_user_first_name_max_length')]
    operations = [migrations.CreateModel(name='User', fields=[
        ('id', models.BigAutoField(primary_key=True, serialize=False)),
        ('password', models.CharField(max_length=128)),
        ('last_login', models.DateTimeField(blank=True, null=True)),
        ('is_superuser', models.BooleanField(default=False)),
        ('username', models.CharField(max_length=150, unique=True, validators=[django.contrib.auth.validators.UnicodeUsernameValidator()])),
        ('first_name', models.CharField(max_length=150, blank=True)),
        ('last_name', models.CharField(max_length=150, blank=True)),
        ('email', models.EmailField(max_length=254, blank=True)),
        ('is_staff', models.BooleanField(default=False)),
        ('is_active', models.BooleanField(default=True)),
        ('date_joined', models.DateTimeField(default=django.utils.timezone.now)),
        ('display_name', models.CharField(max_length=150, blank=True)),
        ('owner_id', models.IntegerField(null=True, blank=True, unique=True)),
        ('groups', models.ManyToManyField(blank=True, to='auth.group', related_name='user_set', related_query_name='user')),
        ('user_permissions', models.ManyToManyField(blank=True, to='auth.permission', related_name='user_set', related_query_name='user')),
    ], options={'permissions': [('manage_diary', 'Can manage diary')]}, managers=[('objects', django.contrib.auth.models.UserManager())])]
