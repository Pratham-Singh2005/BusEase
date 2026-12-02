from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from buses.models import Route, Bus, Schedule
from django.utils import timezone
from datetime import timedelta


class Command(BaseCommand):
    help = 'Seeds the BusEase database with popular stations, routes, buses, and schedules'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING('Seeding popular stations and routes into BusEase...'))

        # Superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@busease.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('  [OK] Superuser: admin / admin123'))

        # Demo user
        if not User.objects.filter(username='demo').exists():
            demo = User.objects.create_user('demo', 'demo@busease.com', 'demo123')
            demo.first_name = 'Demo'
            demo.last_name = 'User'
            demo.save()
            from accounts.models import UserProfile
            UserProfile.objects.create(user=demo, phone='+91 98765 43210', gender='Male')
            self.stdout.write(self.style.SUCCESS('  [OK] Demo user: demo / demo123'))

        # Pratham user
        if not User.objects.filter(username='pratham').exists():
            p = User.objects.create_superuser('pratham', 'pratham@busease.com', 'pratham123')
            p.first_name = 'Pratham'
            p.last_name = 'Jaswal'
            p.save()
            from accounts.models import UserProfile
            UserProfile.objects.create(user=p, phone='+91 98765 43210', gender='Male')
            self.stdout.write(self.style.SUCCESS('  [OK] User: pratham / pratham123'))

        # Comprehensive Popular Station Routes
        routes_data = [
            # Punjab / Chandigarh / Himachal / Regional
            ('Chandigarh', 'Rajpura', 40, 60, True),
            ('Rajpura', 'Chandigarh', 40, 60, True),
            # Rajpura to Haryana routes
            ('Rajpura', 'Ambala', 28, 45, True),
            ('Ambala', 'Rajpura', 28, 45, True),
            ('Rajpura', 'Kurukshetra', 70, 95, True),
            ('Kurukshetra', 'Rajpura', 70, 95, True),
            ('Rajpura', 'Karnal', 105, 140, True),
            ('Karnal', 'Rajpura', 105, 140, True),
            ('Rajpura', 'Panipat', 140, 190, True),
            ('Panipat', 'Rajpura', 140, 190, True),
            ('Rajpura', 'Gurugram', 270, 390, True),
            ('Gurugram', 'Rajpura', 270, 390, True),
            ('Rajpura', 'Rohtak', 190, 260, True),
            ('Rohtak', 'Rajpura', 190, 260, True),
            ('Rajpura', 'Hisar', 195, 270, True),
            ('Hisar', 'Rajpura', 195, 270, True),
            ('Rajpura', 'Haryana (Ambala)', 28, 45, True),
            ('Haryana (Ambala)', 'Rajpura', 28, 45, True),
            ('Rajpura', 'Haryana (Gurugram)', 270, 390, True),
            ('Haryana (Gurugram)', 'Rajpura', 270, 390, True),
            ('Chandigarh', 'Shimla', 115, 220, True),
            ('Shimla', 'Chandigarh', 115, 220, True),
            ('Chandigarh', 'Manali', 310, 650, True),
            ('Manali', 'Chandigarh', 310, 650, True),
            ('Chandigarh', 'Amritsar', 230, 360, True),
            ('Amritsar', 'Chandigarh', 230, 360, True),
            ('Chandigarh', 'Dharamshala', 245, 480, True),
            ('Dharamshala', 'Chandigarh', 245, 480, True),
            ('Chandigarh', 'Patiala', 70, 95, True),
            ('Patiala', 'Chandigarh', 70, 95, True),
            ('Chandigarh', 'Delhi', 260, 380, True),
            ('Delhi', 'Chandigarh', 260, 380, True),
            ('Chandigarh', 'Ambala', 45, 70, True),
            ('Ambala', 'Chandigarh', 45, 70, True),
            ('Chandigarh', 'Ludhiana', 105, 150, True),
            ('Ludhiana', 'Chandigarh', 105, 150, True),
            ('Chandigarh', 'Jalandhar', 150, 220, True),
            ('Jalandhar', 'Chandigarh', 150, 220, True),
            ('Chandigarh', 'Dehradun', 170, 290, True),
            ('Dehradun', 'Chandigarh', 170, 290, True),
            ('Chandigarh', 'Haridwar', 205, 330, True),
            ('Haridwar', 'Chandigarh', 205, 330, True),

            # Delhi Hub & Northern Hill Stations / Heritage
            ('Delhi', 'Manali', 540, 1050, True),
            ('Manali', 'Delhi', 540, 1050, True),
            ('Delhi', 'Shimla', 350, 650, True),
            ('Shimla', 'Delhi', 350, 650, True),
            ('Delhi', 'Dehradun', 250, 420, True),
            ('Dehradun', 'Delhi', 250, 420, True),
            ('Delhi', 'Rishikesh', 240, 390, True),
            ('Rishikesh', 'Delhi', 240, 390, True),
            ('Delhi', 'Haridwar', 220, 350, True),
            ('Delhi', 'Jaipur', 280, 450, True),
            ('Jaipur', 'Delhi', 280, 450, True),
            ('Delhi', 'Agra', 230, 350, True),
            ('Agra', 'Delhi', 230, 350, True),
            ('Delhi', 'Amritsar', 450, 680, True),
            ('Delhi', 'Lucknow', 550, 750, True),
            ('Lucknow', 'Delhi', 550, 750, True),
            ('Delhi', 'Varanasi', 820, 1100, True),
            ('Delhi', 'Ayodhya', 680, 950, True),
            ('Delhi', 'Udaipur', 660, 900, True),
            ('Delhi', 'Mumbai', 1400, 1200, True),
            ('Delhi', 'Hyderabad', 1550, 1800, True),
            ('Hyderabad', 'Delhi', 1550, 1800, True),

            # Rajasthan Heritage Hubs
            ('Jaipur', 'Udaipur', 390, 520, True),
            ('Udaipur', 'Jaipur', 390, 520, True),
            ('Jaipur', 'Jodhpur', 330, 460, True),
            ('Jodhpur', 'Jaipur', 330, 460, True),

            # Western Hubs (Maharashtra & Gujarat)
            ('Mumbai', 'Pune', 150, 300, True),
            ('Pune', 'Mumbai', 150, 300, True),
            ('Mumbai', 'Goa', 590, 950, True),
            ('Goa', 'Mumbai', 590, 950, True),
            ('Pune', 'Goa', 450, 750, True),
            ('Goa', 'Pune', 450, 750, True),
            ('Mumbai', 'Shirdi', 240, 420, True),
            ('Shirdi', 'Mumbai', 240, 420, True),
            ('Pune', 'Shirdi', 200, 350, True),
            ('Mumbai', 'Nashik', 170, 280, True),
            ('Mumbai', 'Surat', 280, 400, True),
            ('Surat', 'Mumbai', 280, 400, True),
            ('Ahmedabad', 'Mumbai', 530, 600, False),
            ('Ahmedabad', 'Udaipur', 260, 380, True),
            ('Indore', 'Bhopal', 190, 260, True),
            ('Bhopal', 'Indore', 190, 260, True),

            # Southern Hubs
            ('Bangalore', 'Mysore', 145, 230, True),
            ('Mysore', 'Bangalore', 145, 230, True),
            ('Bangalore', 'Chennai', 350, 500, True),
            ('Chennai', 'Bangalore', 350, 500, True),
            ('Bangalore', 'Hyderabad', 570, 700, True),
            ('Hyderabad', 'Bangalore', 570, 700, True),
            ('Bangalore', 'Ooty', 270, 480, True),
            ('Ooty', 'Bangalore', 270, 480, True),
            ('Bangalore', 'Goa', 560, 850, True),
            ('Bangalore', 'Tirupati', 250, 380, True),
            ('Bangalore', 'Pondicherry', 310, 460, True),
            ('Bangalore', 'Kochi', 540, 820, True),
            ('Chennai', 'Pondicherry', 150, 220, True),
            ('Chennai', 'Tirupati', 135, 200, True),
            ('Chennai', 'Coimbatore', 500, 600, False),
            ('Chennai', 'Madurai', 460, 580, True),
            ('Kolkata', 'Patna', 580, 650, False),
            ('Kolkata', 'Siliguri', 580, 720, True),
            ('Siliguri', 'Darjeeling', 70, 180, True),
        ]

        routes_dict = {}
        for src, dst, dist, fare, popular in routes_data:
            r, _ = Route.objects.get_or_create(
                source=src, destination=dst,
                defaults={'distance_km': dist, 'base_fare': fare, 'is_popular': popular}
            )
            r.distance_km = dist
            r.base_fare = fare
            r.is_popular = popular
            r.save()
            routes_dict[(src, dst)] = r
        self.stdout.write(self.style.SUCCESS(f'  [OK] {len(routes_dict)} total routes configured across major stations!'))

        # Fleet of Buses (including Volvo, Roadways, SmartBus, Zingbus)
        buses_data = [
            ('BE101', 'BusEase Express', 'AC', 40, True, True, True, True, False, False, 'BusEase Travels'),
            ('BE102', 'BusEase Sleeper', 'Sleeper', 36, True, False, True, True, True, False, 'BusEase Travels'),
            ('BE103', 'BusEase Economy', 'Non-AC', 44, False, False, False, False, False, False, 'BusEase Travels'),
            ('BE104', 'BusEase Royal Luxury', 'Luxury', 32, True, True, True, True, True, True, 'BusEase Travels'),
            ('BE105', 'BusEase Semi-Deluxe', 'Semi-Sleeper', 40, True, True, False, True, False, False, 'BusEase Travels'),
            ('PB201', 'Punjab Roadways AC', 'AC', 42, True, False, True, False, False, False, 'PUNBUS Travels'),
            ('CTU301', 'CTU Express Shuttle', 'Non-AC', 40, False, False, False, False, False, False, 'Chandigarh Transport'),
            ('HR401', 'Haryana Gaurav AC', 'AC', 40, True, True, True, True, False, False, 'Haryana Roadways'),
            ('HRTC501', 'Himachal Himsuta Volvo', 'Luxury', 34, True, True, True, True, True, True, 'HRTC Volvo Express'),
            ('ZB601', 'Zingbus Multi-Axle Volvo', 'Luxury', 36, True, True, True, True, True, True, 'Zingbus Premium'),
            ('IC701', 'IntrCity SmartBus AC', 'AC', 40, True, True, True, True, False, False, 'IntrCity Mobility'),
            ('KSR801', 'KSRTC Airavat Club Class', 'Luxury', 38, True, True, True, True, True, False, 'KSRTC Karnataka'),
            ('MS901', 'MSRTC Shivneri Volvo AC', 'AC', 40, True, True, True, True, False, False, 'MSRTC Maharashtra'),
        ]
        buses_dict = {}
        for bn, name, btype, seats, ac, wifi, usb, water, blanket, snacks, op in buses_data:
            b, _ = Bus.objects.get_or_create(
                bus_number=bn,
                defaults={
                    'bus_name': name, 'bus_type': btype, 'total_seats': seats,
                    'amenities_ac': ac, 'amenities_wifi': wifi, 'amenities_usb': usb,
                    'amenities_water': water, 'amenities_blanket': blanket,
                    'amenities_snacks': snacks, 'operator_name': op
                }
            )
            b.bus_name = name
            b.bus_type = btype
            b.total_seats = seats
            b.amenities_ac = ac
            b.amenities_wifi = wifi
            b.amenities_usb = usb
            b.amenities_water = water
            b.amenities_blanket = blanket
            b.amenities_snacks = snacks
            b.operator_name = op
            b.save()
            buses_dict[bn] = b
        self.stdout.write(self.style.SUCCESS(f'  [OK] {len(buses_dict)} buses ready'))

        # Schedules configuration: (bus_key, (src, dst), fare, dep_hour, dep_min, duration_hours)
        schedule_templates = [
            # Chandigarh <-> Rajpura (7 departures)
            ('CTU301', ('Chandigarh', 'Rajpura'), 55, 7, 30, 1),
            ('BE101', ('Chandigarh', 'Rajpura'), 75, 9, 0, 1),
            ('PB201', ('Chandigarh', 'Rajpura'), 70, 11, 30, 1),
            ('BE105', ('Chandigarh', 'Rajpura'), 80, 14, 0, 1),
            ('CTU301', ('Chandigarh', 'Rajpura'), 55, 16, 30, 1),
            ('BE101', ('Chandigarh', 'Rajpura'), 75, 18, 45, 1),
            ('BE104', ('Chandigarh', 'Rajpura'), 110, 20, 30, 1),

            # Rajpura <-> Chandigarh (5 departures)
            ('CTU301', ('Rajpura', 'Chandigarh'), 55, 8, 45, 1),
            ('BE101', ('Rajpura', 'Chandigarh'), 75, 10, 15, 1),
            ('PB201', ('Rajpura', 'Chandigarh'), 70, 13, 0, 1),
            ('BE105', ('Rajpura', 'Chandigarh'), 80, 15, 30, 1),
            ('BE101', ('Rajpura', 'Chandigarh'), 75, 19, 0, 1),

            # Chandigarh <-> Shimla
            ('HRTC501', ('Chandigarh', 'Shimla'), 320, 6, 30, 3),
            ('CTU301', ('Chandigarh', 'Shimla'), 190, 8, 0, 4),
            ('BE101', ('Chandigarh', 'Shimla'), 260, 11, 30, 3),
            ('HRTC501', ('Shimla', 'Chandigarh'), 320, 14, 0, 3),
            ('BE101', ('Shimla', 'Chandigarh'), 260, 17, 30, 3),

            # Chandigarh <-> Manali
            ('HRTC501', ('Chandigarh', 'Manali'), 850, 7, 0, 8),
            ('ZB601', ('Chandigarh', 'Manali'), 950, 21, 30, 8),
            ('HRTC501', ('Manali', 'Chandigarh'), 850, 8, 30, 8),
            ('ZB601', ('Manali', 'Chandigarh'), 950, 20, 0, 8),

            # Chandigarh <-> Amritsar
            ('PB201', ('Chandigarh', 'Amritsar'), 380, 6, 30, 4),
            ('BE101', ('Chandigarh', 'Amritsar'), 420, 12, 0, 4),
            ('PB201', ('Amritsar', 'Chandigarh'), 380, 14, 0, 4),

            # Chandigarh <-> Dharamshala
            ('HRTC501', ('Chandigarh', 'Dharamshala'), 550, 7, 0, 6),
            ('HRTC501', ('Dharamshala', 'Chandigarh'), 550, 14, 30, 6),

            # Chandigarh <-> Patiala
            ('PB201', ('Chandigarh', 'Patiala'), 95, 8, 0, 2),
            ('BE101', ('Chandigarh', 'Patiala'), 120, 12, 0, 2),
            ('PB201', ('Patiala', 'Chandigarh'), 95, 10, 30, 2),

            # Chandigarh <-> Delhi
            ('BE101', ('Chandigarh', 'Delhi'), 380, 6, 0, 5),
            ('ZB601', ('Chandigarh', 'Delhi'), 550, 10, 0, 4),
            ('BE102', ('Chandigarh', 'Delhi'), 450, 22, 0, 5),
            ('HR401', ('Delhi', 'Chandigarh'), 380, 7, 0, 5),
            ('ZB601', ('Delhi', 'Chandigarh'), 550, 16, 0, 4),
            ('BE102', ('Delhi', 'Chandigarh'), 450, 23, 0, 5),

            # Delhi <-> Manali
            ('HRTC501', ('Delhi', 'Manali'), 1250, 18, 0, 12),
            ('ZB601', ('Delhi', 'Manali'), 1450, 20, 30, 12),
            ('HRTC501', ('Manali', 'Delhi'), 1250, 17, 30, 12),

            # Delhi <-> Shimla
            ('HRTC501', ('Delhi', 'Shimla'), 780, 6, 0, 7),
            ('ZB601', ('Delhi', 'Shimla'), 890, 22, 0, 7),
            ('HRTC501', ('Shimla', 'Delhi'), 780, 10, 0, 7),

            # Delhi <-> Dehradun / Rishikesh / Haridwar
            ('IC701', ('Delhi', 'Dehradun'), 450, 7, 0, 5),
            ('IC701', ('Delhi', 'Rishikesh'), 420, 6, 30, 5),
            ('BE101', ('Delhi', 'Haridwar'), 380, 8, 0, 4),

            # Delhi <-> Agra
            ('BE101', ('Delhi', 'Agra'), 380, 7, 0, 3),
            ('BE104', ('Delhi', 'Agra'), 550, 15, 0, 3),

            # Delhi <-> Jaipur
            ('BE101', ('Delhi', 'Jaipur'), 450, 7, 0, 5),
            ('ZB601', ('Delhi', 'Jaipur'), 580, 14, 0, 5),
            ('BE101', ('Jaipur', 'Delhi'), 450, 16, 0, 5),

            # Delhi <-> Varanasi / Lucknow / Ayodhya
            ('BE102', ('Delhi', 'Lucknow'), 850, 21, 0, 8),
            ('BE102', ('Delhi', 'Varanasi'), 1250, 19, 0, 13),
            ('BE102', ('Delhi', 'Ayodhya'), 1050, 20, 0, 10),

            # Delhi <-> Hyderabad
            ('BE102', ('Delhi', 'Hyderabad'), 1800, 17, 30, 22),
            ('IC701', ('Delhi', 'Hyderabad'), 1950, 19, 0, 21),
            ('ZB601', ('Delhi', 'Hyderabad'), 2450, 20, 30, 20),
            ('BE104', ('Delhi', 'Hyderabad'), 2700, 22, 0, 20),
            ('BE102', ('Hyderabad', 'Delhi'), 1800, 18, 0, 22),
            ('ZB601', ('Hyderabad', 'Delhi'), 2450, 20, 0, 20),

            # Jaipur <-> Udaipur
            ('BE101', ('Jaipur', 'Udaipur'), 550, 8, 0, 6),
            ('BE104', ('Jaipur', 'Udaipur'), 750, 22, 0, 6),

            # Mumbai <-> Pune
            ('MS901', ('Mumbai', 'Pune'), 320, 6, 0, 3),
            ('BE101', ('Mumbai', 'Pune'), 300, 9, 30, 3),
            ('MS901', ('Pune', 'Mumbai'), 320, 15, 0, 3),

            # Mumbai <-> Goa
            ('BE102', ('Mumbai', 'Goa'), 1100, 19, 0, 12),
            ('ZB601', ('Mumbai', 'Goa'), 1450, 21, 0, 11),
            ('BE102', ('Goa', 'Mumbai'), 1100, 18, 30, 12),

            # Mumbai <-> Shirdi / Nashik
            ('MS901', ('Mumbai', 'Shirdi'), 480, 6, 0, 5),
            ('BE101', ('Mumbai', 'Nashik'), 300, 8, 0, 4),

            # Bangalore <-> Mysore
            ('KSR801', ('Bangalore', 'Mysore'), 260, 6, 30, 3),
            ('KSR801', ('Bangalore', 'Mysore'), 260, 10, 0, 3),
            ('KSR801', ('Bangalore', 'Mysore'), 260, 15, 0, 3),
            ('KSR801', ('Mysore', 'Bangalore'), 260, 18, 0, 3),

            # Bangalore <-> Ooty
            ('KSR801', ('Bangalore', 'Ooty'), 620, 22, 0, 7),
            ('KSR801', ('Ooty', 'Bangalore'), 620, 21, 30, 7),

            # Bangalore <-> Chennai
            ('KSR801', ('Bangalore', 'Chennai'), 580, 6, 0, 6),
            ('IC701', ('Bangalore', 'Chennai'), 550, 14, 0, 6),
            ('KSR801', ('Chennai', 'Bangalore'), 580, 16, 0, 6),

            # Bangalore <-> Hyderabad
            ('KSR801', ('Bangalore', 'Hyderabad'), 850, 21, 0, 9),
            ('IC701', ('Hyderabad', 'Bangalore'), 850, 21, 30, 9),

            # Bangalore <-> Tirupati / Pondicherry
            ('KSR801', ('Bangalore', 'Tirupati'), 420, 7, 0, 5),
            ('KSR801', ('Bangalore', 'Pondicherry'), 520, 22, 30, 7),

            # Kolkata <-> Siliguri / Darjeeling
            ('BE102', ('Kolkata', 'Siliguri'), 850, 20, 0, 11),
            ('BE101', ('Siliguri', 'Darjeeling'), 220, 9, 0, 3),
        ]

        # Seed for today (day 0) through next 10 days
        now = timezone.now()
        schedule_count = 0

        for day_offset in range(0, 11):  # 0 = TODAY, 1 = TOMORROW, ..., 10
            base_date = now.date() + timedelta(days=day_offset)
            for bus_key, route_pair, fare, dep_h, dep_m, dur_h in schedule_templates:
                bus = buses_dict.get(bus_key)
                route = routes_dict.get(route_pair)
                if not bus or not route:
                    continue

                dep_datetime = timezone.make_aware(
                    timezone.datetime.combine(base_date, timezone.datetime.min.time().replace(hour=dep_h, minute=dep_m))
                )
                arr_datetime = dep_datetime + timedelta(hours=dur_h)

                s, created = Schedule.objects.get_or_create(
                    bus=bus,
                    route=route,
                    departure_datetime=dep_datetime,
                    defaults={
                        'arrival_datetime': arr_datetime,
                        'fare': fare,
                        'available_seats': bus.total_seats,
                        'status': 'Scheduled'
                    }
                )
                if created:
                    schedule_count += 1

        self.stdout.write(self.style.SUCCESS(f'  [OK] {schedule_count} total schedules active across all stations!'))
        self.stdout.write(self.style.SUCCESS('BusEase stations & routes database updated successfully!'))
