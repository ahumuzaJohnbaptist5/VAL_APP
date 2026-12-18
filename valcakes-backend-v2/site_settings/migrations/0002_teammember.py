from django.db import migrations, models
import django.db.models.deletion


def seed_team(apps, schema_editor):
    TeamMember = apps.get_model('site_settings', 'TeamMember')
    profiles = [
        ('Technical Specialist', 'Looks after the VAL Cakes website and digital systems, helping customers browse products, place orders and connect with the team online.'),
        ('Pastry Chef', 'Prepares and bakes cakes with care, focusing on quality, flavour and a consistently enjoyable experience for customers.'),
        ('Cake Decoration Chef', 'Brings custom cake ideas to life through thoughtful decoration and finishing touches for birthdays, weddings and other occasions.'),
        ('Marketing Specialist', 'Introduces VAL Cakes to new customers, shares product updates and helps communicate our offers and services.'),
        ('Transport & Delivery', 'Coordinates the movement and delivery of cakes and baking supplies, with attention to careful handling and customer communication.'),
    ]
    for order, (role, description) in enumerate(profiles, start=1):
        TeamMember.objects.create(role=role, description=description, display_order=order)


class Migration(migrations.Migration):
    dependencies = [('site_settings', '0001_initial')]

    operations = [
        migrations.CreateModel(
            name='TeamMember',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(blank=True, max_length=120)),
                ('role', models.CharField(max_length=120)),
                ('description', models.TextField(max_length=600)),
                ('image', models.ImageField(blank=True, null=True, upload_to='team/')),
                ('display_order', models.PositiveSmallIntegerField(default=0)),
                ('is_visible', models.BooleanField(default=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={'ordering': ['display_order', 'id']},
        ),
        migrations.RunPython(seed_team, migrations.RunPython.noop),
    ]
