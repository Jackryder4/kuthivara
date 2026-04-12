import json

raw_words = """
Fruits: Apple, Orange, Grape, Mango, Banana, Jackfruit, Pineapple, Strawberry, Kiwi, Lychee, Pear, Peach, Plum, Watermelon, Papaya, Pomegranate, Dragonfruit, Avocado, Blueberry, Raspberry, Blackberry, Cranberry, Fig, Guava, Apricot, Cantaloupe, Cherry, Coconut, Date, Elderberry, Gooseberry, Honeydew, Kumquat, Lemon, Lime, Mandarin, Mulberry, Nectarine, Olive, Passionfruit, Persimmon, Quince, Starfruit, Tamarind, Tangerine.
Vegetables: Tomato, Potato, Carrot, Cabbage, Broccoli, Onion, Garlic, Ginger, Beetroot, Radish, Spinach, Pumpkin, Eggplant, Cucumber, Cauliflower, Chili, Ladyfinger, Asparagus, Bamboo Shoot, Bean Sprout, Bell Pepper, Bitter Gourd, Bok Choy, Brussels Sprout, Celery, Chard, Chive, Corn, Kale, Leek, Lettuce, Mushroom, Okra, Parsnip, Peas, Rhubarb, Shallot, Squash, Sweet Potato, Turnip, Yam, Zucchini.
Meals/Snacks: Pizza, Burger, Pasta, Sushi, Taco, Burrito, Ramen, Biryani, Dosa, Idli, Samosa, Shawarma, Steak, Omelette, Pancake, Waffle, Croissant, Bagel, Sandwich, Hotdog, Nachos, Popcorn, Pretzels, Donut, Cheesecake, Brownie, Ice Cream, Sorbet, Pudding, Custard, Muffin, Cookie, Biscuit, Chocolate, Candy, Lollipop, Marshmallow, Toffee, Macaron.
Drinks: Milk, Tea, Coffee, Espresso, Latte, Cappuccino, Juice, Soda, Lemonade, Smoothie, Milkshake, Water, Wine, Beer, Vodka, Whiskey, Rum, Gin, Tequila, Champagne, Brandy, Cider, Sake, Cocktail, Mocktail, Hot Chocolate, Kombucha, Energy Drink.
Cars & Brands: Toyota, Porsche, Ferrari, Rolls Royce, Dodge, Lamborghini, Bentley, Aston Martin, Bugatti, Maserati, Tesla, BMW, Mercedes, Audi, Volvo, Ford, Chevrolet, Honda, Nissan, Hyundai, Kia, Mazda, Subaru, Volkswagen, Jeep, Land Rover, Jaguar, Lexus, Cadillac, Buick, Chrysler, Mitsubishi, Peugeot, Renault, Fiat, Alfa Romeo.
Bikes: Royal Enfield, Ducati, Honda, Harley Davidson, Kawasaki, Yamaha, Suzuki, Triumph, KTM, Aprilia, Vespa, Jawa, Benelli, Husqvarna, Indian, Norton, MV Agusta, Cagiva, Bajaj, Hero.
Heavy & Other: Cycle, Tricycle, Bicycle, Unicycle, Mountain Bike, BMX, Car, Bike, Jeep, Truck, Bus, Van, Tractor, Bulldozer, Crane, Ambulance, Fire Engine, Tanker, Trailer, Forklift, Excavator, Garbage Truck, Limousine, Monster Truck, Rickshaw, Tuk Tuk, Segway, Skateboard, Scooter, Roller skates, Tank, Panzer, Armored Car.
Aviation & Sea: Fighter Jet, Aircraft, Blimp, Hot air balloon, Helicopter, Glider, Parachute, Drone, Zeppelin, Concorde, Space Shuttle, Rocket, Ship, Boat, Submarine, Yacht, Cruise, Sailboat, Canoe, Kayak, Jet Ski, Ferry, Barge, Hovercraft, Raft.
Global Leaders: Donald Trump, Narendra Modi, Vladimir Putin, Kim Jong Un, Netanyahu, Joe Biden, Justin Trudeau, Boris Johnson, Emmanuel Macron, Rishi Sunak, Xi Jinping, Obama, George Bush, Bill Clinton, Margaret Thatcher, Nelson Mandela, Fidel Castro, Che Guevara, Gandhiji, Ambedkar, Elizabeth, Winston Churchill, Abraham Lincoln, Julius Caesar, Cleopatra, Napoleon, Alexander.
Cinema: Mohanlal, Mammootty, Suresh Gopi, Prithviraj, Fahadh Faasil, Dulquer Salmaan, Nivin Pauly, Tovino Thomas, Jayasurya, Dileep, Manju Warrier, Shobana, Rajanikanth, Kamalhassan, Vijay, Ajith, Suriya, Vikram, Dhanush, Vijay Sethupathi, Johnny Depp, Brad Pitt, DiCaprio, Al Pacino, Robert De Niro, Tom Cruise, Will Smith, The Rock, Scarlett Johansson, Angelina Jolie, Meryl Streep, Jennifer Lawrence, Tom Hanks, Morgan Freeman.
Superheroes: Ironman, Hulk, Thor, Hawkeye, Thanos, Ghost Rider, Captain America, Black Widow, Spider-man, Black Panther, Dr Strange, Loki, Wolverine, Deadpool, Batman, Superman, Wonder Woman, Flash, Aquaman, Joker, Harley Quinn, Cyborg, Green Lantern, Robin, Catwoman, Riddler, Penguin, Bane, Lex Luthor, Darkseid.
Music & Icons: Dua Lipa, Megan Fox, Kendall Jenner, Kim Kardashian, Kylie Jenner, Rihanna, Beyonce, Taylor Swift, Ariana Grande, Billie Eilish, Kanye, Kendrick Lamar, Bruno Mars, Travis Scott, MJ, Tupac, Eminem, Drake, Justin Bieber, Post Malone, Ed Sheeran, Madonna, Freddie Mercury, Elvis Presley, Bob Marley, Adele, Sia, Katy Perry, Lady Gaga.
Billionaires: Elon Musk, Ambani, Adani, Bezos, Zuckerberg, Bill Gates, Steve Jobs, Jack Ma, Sundar Pichai, Satya Nadella, Warren Buffett, Bernard Arnault, Larry Page, Sergey Brin.
Mammals: Lion, Tiger, Elephant, Giraffe, Zebra, Kangaroo, Koala, Panda, Sloth, Bear, Wolf, Fox, Deer, Rabbit, Squirrel, Horse, Cow, Pig, Sheep, Goat, Dog, Cat, Mouse, Rat, Bat, Monkey, Gorilla, Chimpanzee, Orangutan, Hippo, Rhino, Camel, Llama, Cheetah, Leopard, Hyena.
Birds: Dove, Eagle, Sparrow, Parrot, Peacock, Owl, Penguin, Ostrich, Flamingo, Crow, Vulture, Swan, Woodpecker, Hummingbird, Hawk, Falcon, Pelican, Toucan, Turkey, Chicken, Duck, Goose, Seagull, Puffin.
Sea Life: Guppy, Shark, Blue Whale, Orca, Dolphin, Octopus, Crab, Lobster, Seahorse, Starfish, Jellyfish, Turtle, Seal, Walrus, Stingray, Eel, Salmon, Tuna, Clownfish, Squid, Manatee, Otter.
Insects & Others: Ant, Bee, Butterfly, Moth, Grasshopper, Cricket, Beetle, Ladybug, Mosquito, Fly, Spider, Scorpion, Centipede, Snail, Slug, Worm, Snake, Lizard, Crocodile, Alligator, Frog, Toad, Chameleon, Iguana.
Flowers & Plants: Lotus, Rose, Lily, Tulip, Sunflower, Jasmine, Orchid, Hibiscus, Daisy, Lavender, Poppy, Cactus, Fern, Moss, Oak, Pine, Maple, Willow, Palm, Bamboo, Baobab, Bonsai, Seaweed.
Apps & Social: Instagram, WhatsApp, Facebook, Snapchat, X, TikTok, LinkedIn, Reddit, Pinterest, Telegram, Discord, Threads, Netflix, Amazon, Hotstar, HBO, Hulu, Disney Plus, YouTube, Apple TV, Spotify, Apple Music, Kindle, Audible, Tinder, Bumble, Uber, Airbnb, Zoom, Slack, Skype.
Hardware: Powerbank, Mobile, Laptop, Palmtop, Tablet, Desktop, Smartwatch, Headphones, Earbuds, Router, Keyboard, Mouse, Joystick, Monitor, Printer, Scanner, Camera, Lens, Tripod, Microchip, CPU, Hard Drive, USB, Console, PlayStation, Xbox, Nintendo.
Household Items: TV, Fridge, Washing Machine, Microwave, Toaster, Air Conditioner, Fan, Heater, Blender, Iron, Vacuum Cleaner, Lamp, Clock, Mirror, Sofa, Bed, Pillow, Blanket, Curtain, Wardrobe, Chair, Table, Desk, Rug, Vase, Scissors, Needle, Thread.
Sports: Cricket, Football, Basketball, Tennis, Golf, Rugby, Baseball, Hockey, Volleyball, Badminton, Boxing, Wrestling, Karate, Fencing, Archery, Bowling, Surfing, Skiing, Snowboarding, Skating, Chess, Poker, Dice, Ball, Bat, Racket, Helmet, Trophy, Medal.
Tools & Materials: Gold, Silver, Iron, Copper, Nickel, Bronze, Diamond, Platinum, Steel, Aluminum, Lead, Mercury, Carbon, Hammer, Screwdriver, Wrench, Pliers, Saw, Drill, Axe, Shovel, Rake, Ladder, Rope, Chain, Glue, Tape.
History & Space: Rocket, Astronaut, Jupiter, Mars, Saturn, Moon, Sun, Comet, Asteroid, Galaxy, Nebula, Alien, UFO, Black Hole, White Hole, Einstein, Isaac Newton, Tesla, Pyramid, Sphinx, Castle, Tower, Bridge, Statue of Liberty, Eiffel Tower.
Adult/Mature: Weed, Smoke, Lighter, Cigarette, Alcohol, Rolling Paper, Bong, Hookah, Cigar, Matches, Beer, Whiskey, Vodka, Condom, Bikini, Dildo, Lingerie, Handcuffs, Whip, Latex, Corset, Underwear.
Verbs (Actions): Push, Hit, Bite, Fall, Trip, Jump, Run, Kick, Punch, Swim, Fly, Climb, Dance, Scream, Laugh, Cry, Sleep, Eat, Drink, Draw, Paint, Write, Read, Code, Type, Sing, Drive, Fight, Cook, Clean, Steal, Hide, Dig, Plant, Obey, Command, Order, Punish, Arrest, Judge, Rule, Lead, Follow, Teach, Learn, Think, Pray, Meditate, Kiss, Hug, Wave.
Adverbs: Quickly, Slowly, Angrily, Silently, Loudly, Happily, Sadly, Bravely, Lazily, Neatly, Messily, Carefully, Randomly, Strictly, Softly, Darkly, Brightly, Beautifully, Ugly, Calmly, Fiercely, Gently, Heavily, Lightly.
Relationships: Bestie, Side Chick, Hookup, Casual, Wife, Monogamy, Husband, Partner, Ex, Crush, Date, Wedding, Divorce, Father, Mother, Brother, Sister, Friend, Enemy, Boss, Worker, Student, Doctor, Nurse, Pilot, Police, Soldier.
"""
final_words = []
for line in raw_words.strip().split('\n'):
    if ':' in line: line = line.split(':')[1]
    cleaned = line.replace('.', '')
    words = [w.strip() for w in cleaned.split(',')]
    final_words.extend([w for w in words if len(w) > 0])
with open('words.json', 'w') as f:
    json.dump(list(set(final_words)), f)
print(f"Loaded {len(set(final_words))} unique words!")
