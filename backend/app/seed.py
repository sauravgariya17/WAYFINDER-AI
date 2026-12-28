"""Idempotent seed script for WAYFINDER AI Indian geography & destinations.

Run with:
    python -m app.seed
"""

from decimal import Decimal

from app.core.database import SessionLocal
from app.models.city import City
from app.models.country import Country
from app.models.destination import Destination
from app.models.state import State

SEED_DATA = {
    "country": {
        "name": "India",
        "code": "IN",
        "description": "A diverse South Asian nation spanning the Himalayas, deserts, coastlines, backwaters, and ancient heritage cities.",
        "currency_code": "INR",
        "continent": "Asia",
    },
    "states": [
        {
            "name": "Uttarakhand",
            "code": "UK",
            "description": "Himalayan state known for yoga retreats, river rafting, hill stations, and pilgrimage towns.",
            "cities": [
                {
                    "name": "Rishikesh",
                    "description": "Yoga capital of the world along the Ganges with adventure sports and ashrams.",
                    "latitude": 30.0869,
                    "longitude": 78.2676,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Triveni Ghat",
                            "description": "Sacred bathing ghat known for the evening Ganga Aarti ceremony.",
                            "category": "Spiritual",
                            "latitude": 30.1033,
                            "longitude": 78.2948,
                            "entry_fee": Decimal("0.00"),
                            "estimated_duration_minutes": 90,
                            "best_season": "September to April",
                            "is_featured": True,
                        },
                        {
                            "name": "Lakshman Jhula Area",
                            "description": "Historic riverfront quarter lined with cafes, temples, and suspension bridge views.",
                            "category": "Sightseeing",
                            "latitude": 30.1257,
                            "longitude": 78.3292,
                            "entry_fee": Decimal("0.00"),
                            "estimated_duration_minutes": 120,
                            "best_season": "October to March",
                            "is_featured": False,
                        },
                        {
                            "name": "Neer Garh Waterfall",
                            "description": "Tiered forest waterfall accessible via a short scenic trek above Rishikesh.",
                            "category": "Hidden Gem",
                            "latitude": 30.1449,
                            "longitude": 78.3340,
                            "estimated_duration_minutes": 150,
                            "best_season": "March to June, September to November",
                            "is_hidden_gem": True,
                        },
                    ],
                },
                {
                    "name": "Nainital",
                    "description": "Picturesque Kumaon hill station built around a crescent-shaped volcanic lake.",
                    "latitude": 29.3919,
                    "longitude": 79.4542,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Naini Lake",
                            "description": "Scenic freshwater lake ideal for boating and lakeside walks along Mall Road.",
                            "category": "Nature",
                            "latitude": 29.3803,
                            "longitude": 79.4636,
                            "estimated_duration_minutes": 120,
                            "best_season": "March to June, October to November",
                            "is_featured": True,
                        },
                        {
                            "name": "Pangot",
                            "description": "Quiet mountain hamlet famed for birdwatching and oak-rhododendron trails.",
                            "category": "Nature",
                            "latitude": 29.4242,
                            "longitude": 79.4242,
                            "entry_fee": Decimal("0.00"),
                            "estimated_duration_minutes": 240,
                            "best_season": "October to April",
                            "is_hidden_gem": True,
                        },
                    ],
                },
            ],
        },
        {
            "name": "Himachal Pradesh",
            "code": "HP",
            "description": "Mountain state featuring pine valleys, colonial hill towns, monasteries, and high-altitude passes.",
            "cities": [
                {
                    "name": "Manali",
                    "description": "Popular Kullu Valley resort town and gateway to Solang Valley and Rohtang.",
                    "latitude": 32.2396,
                    "longitude": 77.1887,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Hadimba Devi Temple",
                            "description": "Four-tiered wooden pagoda temple set amid towering cedar trees.",
                            "category": "Heritage",
                            "latitude": 32.2484,
                            "longitude": 77.1809,
                            "entry_fee": Decimal("0.00"),
                            "estimated_duration_minutes": 60,
                            "best_season": "March to June, October to February",
                            "is_featured": True,
                        },
                        {
                            "name": "Solang Valley",
                            "description": "Alpine valley offering paragliding, cable car rides, and winter snow activities.",
                            "category": "Adventure",
                            "latitude": 32.3161,
                            "longitude": 77.1570,
                            "estimated_duration_minutes": 240,
                            "best_season": "December to February (snow), April to June",
                            "is_featured": True,
                        },
                    ],
                },
                {
                    "name": "Dharamshala",
                    "description": "Serene Kangra Valley town home to McLeod Ganj and Tibetan Buddhist culture.",
                    "latitude": 32.2190,
                    "longitude": 76.3234,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Triund Trek Trailhead",
                            "description": "Moderate ridge trek with panoramic views of the Dhauladhar range.",
                            "category": "Adventure",
                            "latitude": 32.2478,
                            "longitude": 76.3326,
                            "estimated_duration_minutes": 360,
                            "best_season": "March to June, September to November",
                            "is_featured": True,
                        },
                        {
                            "name": "Naddi Viewpoint",
                            "description": "Peaceful sunset viewpoint overlooking the snow-capped Dhauladhar peaks.",
                            "category": "Hidden Gem",
                            "latitude": 32.2535,
                            "longitude": 76.3087,
                            "entry_fee": Decimal("0.00"),
                            "estimated_duration_minutes": 90,
                            "best_season": "October to May",
                            "is_hidden_gem": True,
                        },
                    ],
                },
            ],
        },
        {
            "name": "Uttar Pradesh",
            "code": "UP",
            "description": "Cultural heartland home to the Taj Mahal, Varanasi ghats, and rich Mughal and Hindu heritage.",
            "cities": [
                {
                    "name": "Agra",
                    "description": "Historic Yamuna river city celebrated for Mughal architectural masterpieces.",
                    "latitude": 27.1767,
                    "longitude": 78.0081,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Taj Mahal",
                            "description": "UNESCO World Heritage white marble mausoleum built by Emperor Shah Jahan.",
                            "category": "Heritage",
                            "latitude": 27.1751,
                            "longitude": 78.0421,
                            "estimated_duration_minutes": 180,
                            "best_season": "October to March",
                            "opening_hours": "Sunrise to Sunset (Closed Fridays)",
                            "is_featured": True,
                        },
                        {
                            "name": "Agra Fort",
                            "description": "Massive red sandstone fortress complex serving as the Mughal imperial residence.",
                            "category": "Heritage",
                            "latitude": 27.1795,
                            "longitude": 78.0211,
                            "estimated_duration_minutes": 120,
                            "best_season": "October to March",
                            "opening_hours": "Sunrise to Sunset",
                        },
                    ],
                },
                {
                    "name": "Varanasi",
                    "description": "One of the world's oldest living cities, famed for riverfront ghats and classical music.",
                    "latitude": 25.3176,
                    "longitude": 82.9739,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Dashashwamedh Ghat",
                            "description": "Vibrant main ghat hosting the nightly Ganga Aarti ritual.",
                            "category": "Spiritual",
                            "latitude": 25.3069,
                            "longitude": 83.0104,
                            "entry_fee": Decimal("0.00"),
                            "estimated_duration_minutes": 120,
                            "best_season": "October to March",
                            "is_featured": True,
                        },
                        {
                            "name": "Sarnath",
                            "description": "Tranquil Buddhist pilgrimage park where Gautama Buddha delivered his first sermon.",
                            "category": "Heritage",
                            "latitude": 25.3811,
                            "longitude": 83.0214,
                            "estimated_duration_minutes": 150,
                            "best_season": "October to March",
                        },
                    ],
                },
            ],
        },
        {
            "name": "Rajasthan",
            "code": "RJ",
            "description": "Land of royal palaces, desert dunes, vibrant bazaars, and UNESCO hill forts.",
            "cities": [
                {
                    "name": "Jaipur",
                    "description": "The Pink City, capital of Rajasthan and part of India's Golden Triangle.",
                    "latitude": 26.9124,
                    "longitude": 75.7873,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Amber Fort",
                            "description": "Grand hilltop fortress overlooking Maota Lake featuring Rajput-Mughal architecture.",
                            "category": "Heritage",
                            "latitude": 26.9855,
                            "longitude": 75.8513,
                            "estimated_duration_minutes": 180,
                            "best_season": "October to March",
                            "is_featured": True,
                        },
                        {
                            "name": "Hawa Mahal",
                            "description": "Iconic pink sandstone facade with 953 intricate latticed windows.",
                            "category": "Heritage",
                            "latitude": 26.9239,
                            "longitude": 75.8267,
                            "estimated_duration_minutes": 60,
                            "best_season": "October to March",
                        },
                        {
                            "name": "Panna Meena ka Kund",
                            "description": "Symmetrical historic stepwell tucked near Amber Fort, ideal for quiet photography.",
                            "category": "Hidden Gem",
                            "latitude": 26.9896,
                            "longitude": 75.8519,
                            "entry_fee": Decimal("0.00"),
                            "estimated_duration_minutes": 45,
                            "best_season": "October to March",
                            "is_hidden_gem": True,
                        },
                    ],
                },
                {
                    "name": "Udaipur",
                    "description": "City of Lakes renowned for white marble palaces and romantic boat rides.",
                    "latitude": 24.5854,
                    "longitude": 73.7125,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Lake Pichola",
                            "description": "Artificial freshwater lake flanked by palaces, temples, and ghats.",
                            "category": "Nature",
                            "latitude": 24.5718,
                            "longitude": 73.6795,
                            "estimated_duration_minutes": 120,
                            "best_season": "September to March",
                            "is_featured": True,
                        },
                        {
                            "name": "City Palace Udaipur",
                            "description": "Sprawling lakeside royal complex with museums, courtyards, and terraces.",
                            "category": "Heritage",
                            "latitude": 24.5764,
                            "longitude": 73.6835,
                            "estimated_duration_minutes": 180,
                            "best_season": "October to March",
                        },
                    ],
                },
            ],
        },
        {
            "name": "Delhi",
            "code": "DL",
            "description": "India's national capital blending ancient monuments, bustling food lanes, and modern avenues.",
            "cities": [
                {
                    "name": "New Delhi",
                    "description": "Capital metropolis featuring Lutyens' boulevards, Mughal tombs, and vibrant markets.",
                    "latitude": 28.6139,
                    "longitude": 77.2090,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Qutub Minar",
                            "description": "UNESCO-listed 73-metre victory tower surrounded by Indo-Islamic ruins.",
                            "category": "Heritage",
                            "latitude": 28.5245,
                            "longitude": 77.1855,
                            "estimated_duration_minutes": 120,
                            "best_season": "October to March",
                            "opening_hours": "Sunrise to Sunset",
                            "is_featured": True,
                        },
                        {
                            "name": "Humayun's Tomb",
                            "description": "Symmetrical garden tomb that inspired the architectural design of the Taj Mahal.",
                            "category": "Heritage",
                            "latitude": 28.5933,
                            "longitude": 77.2507,
                            "estimated_duration_minutes": 120,
                            "best_season": "October to March",
                        },
                        {
                            "name": "Sunder Nursery",
                            "description": "Restored heritage park with Mughal pavilions, botanical gardens, and weekend markets.",
                            "category": "Nature",
                            "latitude": 28.5937,
                            "longitude": 77.2450,
                            "estimated_duration_minutes": 120,
                            "best_season": "October to March",
                            "is_hidden_gem": True,
                        },
                    ],
                },
            ],
        },
        {
            "name": "Goa",
            "code": "GA",
            "description": "Coastal paradise famed for golden beaches, Indo-Portuguese architecture, and seafood.",
            "cities": [
                {
                    "name": "Panaji",
                    "description": "Relaxed state capital featuring the pastel Latin Quarter of Fontainhas.",
                    "latitude": 15.4909,
                    "longitude": 73.8278,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Fontainhas Latin Quarter",
                            "description": "Walkable heritage neighborhood of Portuguese villas, art galleries, and bakeries.",
                            "category": "Culture",
                            "latitude": 15.4963,
                            "longitude": 73.8313,
                            "entry_fee": Decimal("0.00"),
                            "estimated_duration_minutes": 120,
                            "best_season": "November to February",
                            "is_featured": True,
                        },
                        {
                            "name": "Divar Island",
                            "description": "Quiet Mandovi river island reached by ferry with mangrove lanes and old chapels.",
                            "category": "Hidden Gem",
                            "latitude": 15.5180,
                            "longitude": 73.9038,
                            "entry_fee": Decimal("0.00"),
                            "estimated_duration_minutes": 180,
                            "best_season": "October to March",
                            "is_hidden_gem": True,
                        },
                    ],
                },
                {
                    "name": "Palolem",
                    "description": "Crescent-shaped South Goa beach town known for calm waters and scenic sunsets.",
                    "latitude": 15.0100,
                    "longitude": 74.0232,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Palolem Beach",
                            "description": "Calm crescent bay popular for kayaking, swimming, and beachside dining.",
                            "category": "Beach",
                            "latitude": 15.0100,
                            "longitude": 74.0232,
                            "entry_fee": Decimal("0.00"),
                            "estimated_duration_minutes": 240,
                            "best_season": "November to March",
                            "is_featured": True,
                        },
                    ],
                },
            ],
        },
        {
            "name": "Kerala",
            "code": "KL",
            "description": "Tropical southwestern state celebrated for palm-lined backwaters, tea hills, and Ayurveda.",
            "cities": [
                {
                    "name": "Munnar",
                    "description": "High-altitude Western Ghats hill station blanketed in rolling tea plantations.",
                    "latitude": 10.0889,
                    "longitude": 77.0595,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Eravikulam National Park",
                            "description": "Mountain sanctuary home to the endangered Nilgiri tahr and sweeping grasslands.",
                            "category": "Nature",
                            "latitude": 10.1931,
                            "longitude": 77.0599,
                            "estimated_duration_minutes": 180,
                            "best_season": "September to March",
                            "is_featured": True,
                        },
                        {
                            "name": "Kolukkumalai Tea Estate",
                            "description": "High-elevation orthodox tea estate reachable by jeep ride with sunrise vistas.",
                            "category": "Hidden Gem",
                            "latitude": 10.0792,
                            "longitude": 77.2244,
                            "estimated_duration_minutes": 240,
                            "best_season": "September to March",
                            "is_hidden_gem": True,
                        },
                    ],
                },
                {
                    "name": "Alleppey",
                    "description": "Alappuzha's iconic canal network known for traditional houseboat cruises.",
                    "latitude": 9.4981,
                    "longitude": 76.3388,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Alappuzha Backwaters",
                            "description": "Serene labyrinth of lagoons, paddy fields, and coconut groves navigated by boat.",
                            "category": "Nature",
                            "latitude": 9.5005,
                            "longitude": 76.3514,
                            "estimated_duration_minutes": 300,
                            "best_season": "October to February",
                            "is_featured": True,
                        },
                    ],
                },
            ],
        },
        {
            "name": "Maharashtra",
            "code": "MH",
            "description": "Dynamic western state uniting Mumbai, Sahyadri forts, vineyards, and ancient rock-cut caves.",
            "cities": [
                {
                    "name": "Mumbai",
                    "description": "India's financial capital framed by the Arabian Sea, heritage architecture, and street food.",
                    "latitude": 19.0760,
                    "longitude": 72.8777,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Gateway of India",
                            "description": "Iconic basalt waterfront arch monument overlooking Mumbai Harbour.",
                            "category": "Heritage",
                            "latitude": 18.9220,
                            "longitude": 72.8347,
                            "entry_fee": Decimal("0.00"),
                            "estimated_duration_minutes": 60,
                            "best_season": "October to February",
                            "is_featured": True,
                        },
                        {
                            "name": "Marine Drive",
                            "description": "Sweeping coastal promenade famous for sea breezes and evening city lights.",
                            "category": "Sightseeing",
                            "latitude": 18.9438,
                            "longitude": 72.8234,
                            "entry_fee": Decimal("0.00"),
                            "estimated_duration_minutes": 90,
                            "best_season": "October to March",
                        },
                    ],
                },
                {
                    "name": "Aurangabad",
                    "description": "Gateway to the UNESCO-listed Ajanta and Ellora rock-cut cave complexes.",
                    "latitude": 19.8762,
                    "longitude": 75.3433,
                    "is_popular": False,
                    "destinations": [
                        {
                            "name": "Ellora Caves",
                            "description": "Monumental rock-cut Hindu, Buddhist, and Jain temples carved from basalt cliffs.",
                            "category": "Heritage",
                            "latitude": 20.0268,
                            "longitude": 75.1791,
                            "estimated_duration_minutes": 240,
                            "best_season": "October to March",
                            "opening_hours": "Sunrise to Sunset (Closed Tuesdays)",
                            "is_featured": True,
                        },
                    ],
                },
            ],
        },
        {
            "name": "Karnataka",
            "code": "KA",
            "description": "Southern state offering coffee estates, Vijayanagara ruins, coastal beaches, and tech hubs.",
            "cities": [
                {
                    "name": "Hampi",
                    "description": "UNESCO World Heritage boulder-strewn landscape holding ruins of the Vijayanagara Empire.",
                    "latitude": 15.3350,
                    "longitude": 76.4600,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Virupaksha Temple",
                            "description": "Ancient active temple anchoring the historic Hampi Bazaar street.",
                            "category": "Heritage",
                            "latitude": 15.3350,
                            "longitude": 76.4600,
                            "estimated_duration_minutes": 90,
                            "best_season": "October to February",
                            "is_featured": True,
                        },
                        {
                            "name": "Matanga Hill",
                            "description": "Highest vantage point in Hampi, prized for sunrise and sunset panoramas.",
                            "category": "Adventure",
                            "latitude": 15.3357,
                            "longitude": 76.4688,
                            "entry_fee": Decimal("0.00"),
                            "estimated_duration_minutes": 120,
                            "best_season": "October to February",
                            "is_hidden_gem": True,
                        },
                    ],
                },
                {
                    "name": "Coorg",
                    "description": "Misty Kodagu highlands famed for coffee estates, spice groves, and waterfalls.",
                    "latitude": 12.3375,
                    "longitude": 75.8069,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Abbey Falls",
                            "description": "Cascading waterfall framed by coffee and spice plantations outside Madikeri.",
                            "category": "Nature",
                            "latitude": 12.4567,
                            "longitude": 75.7166,
                            "estimated_duration_minutes": 90,
                            "best_season": "September to March",
                        },
                    ],
                },
            ],
        },
        {
            "name": "Tamil Nadu",
            "code": "TN",
            "description": "Rich Dravidian heritage state known for towering gopuram temples, hill stations, and coastal towns.",
            "cities": [
                {
                    "name": "Madurai",
                    "description": "Ancient temple city renowned for vibrant architecture and classic South Indian cuisine.",
                    "latitude": 9.9252,
                    "longitude": 78.1198,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Meenakshi Amman Temple",
                            "description": "Historic Dravidian temple complex adorned with vividly sculpted gopuram towers.",
                            "category": "Heritage",
                            "latitude": 9.9195,
                            "longitude": 78.1193,
                            "entry_fee": Decimal("0.00"),
                            "estimated_duration_minutes": 150,
                            "best_season": "October to March",
                            "is_featured": True,
                        },
                    ],
                },
                {
                    "name": "Ooty",
                    "description": "Nilgiri hill station known for botanical gardens, heritage railway, and rolling tea hills.",
                    "latitude": 11.4102,
                    "longitude": 76.6950,
                    "is_popular": True,
                    "destinations": [
                        {
                            "name": "Ooty Botanical Gardens",
                            "description": "Terraced Victorian-era gardens spanning rare flora and a fossilized tree trunk.",
                            "category": "Nature",
                            "latitude": 11.4191,
                            "longitude": 76.7115,
                            "estimated_duration_minutes": 120,
                            "best_season": "April to June, September to November",
                        },
                        {
                            "name": "Avalanche Lake",
                            "description": "Secluded Nilgiri lake surrounded by shola forests and rolling meadows.",
                            "category": "Hidden Gem",
                            "latitude": 11.3000,
                            "longitude": 76.5900,
                            "estimated_duration_minutes": 180,
                            "best_season": "October to April",
                            "is_hidden_gem": True,
                        },
                    ],
                },
            ],
        },
    ],
}


def seed_destinations() -> dict[str, int]:
    db = SessionLocal()
    counts = {"countries": 0, "states": 0, "cities": 0, "destinations": 0}
    try:
        c_data = SEED_DATA["country"]
        country = db.query(Country).filter(Country.code == c_data["code"]).first()
        if country is None:
            country = Country(**c_data)
            db.add(country)
            db.flush()
            counts["countries"] += 1
        else:
            for k, v in c_data.items():
                if getattr(country, k, None) in (None, ""):
                    setattr(country, k, v)

        for s_data in SEED_DATA["states"]:
            state = (
                db.query(State)
                .filter(State.country_id == country.id, State.name == s_data["name"])
                .first()
            )
            if state is None:
                state = State(
                    name=s_data["name"],
                    code=s_data["code"],
                    description=s_data["description"],
                    country_id=country.id,
                )
                db.add(state)
                db.flush()
                counts["states"] += 1

            for city_data in s_data["cities"]:
                city = (
                    db.query(City)
                    .filter(City.state_id == state.id, City.name == city_data["name"])
                    .first()
                )
                if city is None:
                    city = City(
                        name=city_data["name"],
                        description=city_data["description"],
                        latitude=city_data["latitude"],
                        longitude=city_data["longitude"],
                        is_popular=city_data["is_popular"],
                        state_id=state.id,
                    )
                    db.add(city)
                    db.flush()
                    counts["cities"] += 1

                for d_data in city_data["destinations"]:
                    existing = (
                        db.query(Destination)
                        .filter(
                            Destination.city_id == city.id,
                            Destination.name == d_data["name"],
                        )
                        .first()
                    )
                    if existing is None:
                        dest = Destination(city_id=city.id, **d_data)
                        db.add(dest)
                        counts["destinations"] += 1

        db.commit()
        return counts
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    result = seed_destinations()
    print(f"Seed complete — created: {result}")
