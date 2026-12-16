from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak

from products.models import Product


PRODUCTS_DATA = [
    {
        "name": "SoundWave Pro ANC Headphones",
        "slug": "soundwave-pro-anc-headphones",
        "brand": "SoundWave",
        "category": Product.CATEGORY_ELECTRONICS,
        "price": "199.99",
        "rating": "4.7",
        "review_count": 215,
        "warranty": "2 Years Limited Warranty",
        "short_description": "Over-ear wireless headphones with hybrid Active Noise Cancellation, 30-hour battery life, and Bluetooth 5.3.",
        "pdf_filename": "SoundWave_Headphones_Guide.pdf",
        "keywords": "headphones, wireless headphones, headset, anc, soundwave, over-ear, audio",
        "icon_type": "headphones",
        "accent": "#1e3a8a",
        "pages": [
            [
                ("Product Overview", (
                    "The SoundWave Pro ANC Headphones are engineered for immersive listening at home, in the office, "
                    "and during travel. Built with custom 40mm dynamic neodymium drivers and acoustic memory-foam ear cushions, "
                    "these over-ear wireless headphones deliver balanced studio-grade audio with deep bass and crisp vocal clarity. "
                    "The lightweight anodized aluminum headband distributes clamping pressure evenly so you can wear the headset "
                    "comfortably during long flights, work sessions, or study marathons. Every pair undergoes individual acoustic "
                    "calibration before leaving the factory and includes a hardshell travel case, a USB-C fast charging cable, and "
                    "a 3.5mm braided auxiliary cable for wired studio or airplane entertainment playback."
                )),
            ],
            [
                ("Key Features", (
                    "The SoundWave Pro ANC Headphones come with hybrid Active Noise Cancellation (ANC) that reduces ambient "
                    "low-frequency engine and office noise by up to 38 dB using four outward and inward-facing microphones. "
                    "A dedicated Transparency Mode lets outside voices and announcements pass through clearly with a single tap "
                    "on the left earcup. Users get up to 30 hours of continuous wireless playback with ANC enabled, or up to "
                    "42 hours with ANC turned off. Fast charging support via USB-C delivers 5 hours of listening from just a "
                    "10-minute charge. Bluetooth 5.3 connectivity provides ultra-stable low-latency wireless audio and dual-device "
                    "multipoint pairing. Dual beamforming call microphones isolate your voice during video meetings even in breezy outdoor environments."
                )),
                ("Technical Specifications", (
                    "Driver Size: 40mm dynamic neodymium transducers. Frequency Response: 20 Hz to 20,000 Hz. "
                    "Impedance: 32 Ohms in passive wired mode. Wireless Chipset: Bluetooth 5.3 supporting AAC, SBC, and LDAC codecs "
                    "with an operating range up to 15 meters (50 feet) unobstructed. Battery Capacity: 750 mAh lithium-ion rechargeable "
                    "battery requiring 2 hours for a full 0 to 100 percent charge via 5V/2A USB-C power adapter. Weight: 254 grams. "
                    "Built-in controls include tactile volume rocker, power/pairing toggle, and capacitive touch panel for track skip "
                    "and voice assistant activation. Water Resistance: IPX4 splash water resistant against light sweat and drizzle, "
                    "though they are not waterproof and must never be submerged in water or worn while swimming."
                )),
            ],
            [
                ("Compatibility and Connectivity", (
                    "The SoundWave Pro ANC Headphones are universally compatible with iOS, Android, Windows 10 and 11, macOS, "
                    "Linux PCs, tablets, and smart TVs supporting standard Bluetooth A2DP and HFP profiles. Multipoint Bluetooth 5.3 "
                    "allows simultaneous pairing to two host devices, such as your laptop for conference calls and your smartphone "
                    "for music, switching automatically when a call arrives. For zero-latency gaming or older in-flight entertainment "
                    "jacks without Bluetooth, plug in the supplied 3.5mm TRS audio cable; the headphones operate passively even when "
                    "the battery is depleted. Voice assistants including Siri, Google Assistant, and Alexa can be triggered by holding "
                    "the multifunction button for two seconds."
                )),
            ],
            [
                ("Usage Instructions and Care", (
                    "Before first use, charge the SoundWave Pro ANC Headphones fully until the status LED turns solid green. "
                    "To pair, press and hold the power button for 3 seconds until the LED flashes blue and red, then select "
                    "'SoundWave Pro ANC' from your device's Bluetooth menu. Press the ANC button once to cycle between Active Noise "
                    "Cancellation, Transparency Mode, and Normal Mode. Clean the protein-leather earpads gently with a soft dry "
                    "microfiber cloth; avoid alcohol wipes or abrasive solvents. Store folded flat inside the carrying case away from "
                    "extreme heat above 45 degrees Celsius. Because the headphones carry only an IPX4 splash rating, keep them out of "
                    "heavy rain, showers, and swimming pools."
                )),
                ("Warranty and Support", (
                    "Your SoundWave Pro ANC Headphones are backed by a 2 Years Limited Warranty from the original date of purchase. "
                    "This warranty covers manufacturing defects in materials, electronics, battery cells, and headband hinges under "
                    "normal consumer use. It does not cover accidental drop damage, liquid immersion beyond IPX4 splash exposure, "
                    "cosmetic wear on ear cushions, or unauthorized third-party repairs. To initiate a warranty claim, keep your "
                    "dated proof of purchase and serial number located inside the right earcup yoke, and contact SoundWave Support "
                    "at support@soundwave-example.com for a prepaid replacement authorization."
                )),
            ],
        ],
    },
    {
        "name": "AeroBook Ultra 15 Laptop",
        "slug": "aerobook-ultra-15-laptop",
        "brand": "TechPro",
        "category": Product.CATEGORY_ELECTRONICS,
        "price": "999.99",
        "rating": "4.8",
        "review_count": 142,
        "warranty": "2 Years Manufacturer Warranty",
        "short_description": "15.6-inch 2.5K IPS ultrabook with 16GB RAM, 512GB NVMe SSD, backlit keyboard, and 14-hour battery life.",
        "pdf_filename": "AeroBook_Ultra_15_Guide.pdf",
        "keywords": "laptop, notebook, ultrabook, computer, pc, aerobook, techpro",
        "icon_type": "laptop",
        "accent": "#0f766e",
        "pages": [
            [
                ("Product Overview", (
                    "The AeroBook Ultra 15 Laptop by TechPro combines desktop-class productivity with a slim 1.48 kg CNC-machined "
                    "aluminum chassis. Designed for software developers, students, and remote professionals, it features a vibrant "
                    "15.6-inch anti-glare 2.5K IPS display with 100 percent sRGB color accuracy and narrow 4.5mm bezels. "
                    "Silent dual-fan vapor chamber cooling maintains sustained performance during code compilation, video editing, "
                    "or heavy spreadsheet modeling while keeping surface temperatures comfortable on your lap. A precision glass "
                    "trackpad, full-size backlit keyboard with 1.5mm key travel, and physical webcam privacy shutter come standard."
                )),
            ],
            [
                ("Key Features", (
                    "Key features of the AeroBook Ultra 15 Laptop include a 12-core hybrid processor boosting up to 4.8 GHz, "
                    "16GB high-speed LPDDR5 memory, and a 512GB PCIe Gen4 NVMe solid-state drive that boots the operating system "
                    "in under 8 seconds. Its 72Wh battery delivers up to 14 hours of mixed web browsing and document work, and "
                    "supports 65W USB-C Power Delivery fast charging to reach 50 percent capacity in 35 minutes. Additional "
                    "highlights include Wi-Fi 6E wireless networking, Bluetooth 5.3, a fingerprint power button for instant login, "
                    "and dual stereo speakers tuned for clear conference calls."
                )),
                ("Technical Specifications", (
                    "Display: 15.6-inch 2560 x 1600 IPS panel, 120Hz refresh rate, 400 nits peak brightness, matte anti-glare coating. "
                    "Processor: 12-core / 16-thread mobile CPU with integrated 12-core graphics. Memory: 16GB LPDDR5-6400 dual-channel "
                    "(soldered). Storage: 512GB M.2 2280 NVMe SSD (user-upgradeable up to 2TB). Ports: Two Thunderbolt 4 / USB-C "
                    "ports with DisplayPort 1.4 and Power Delivery, two USB-A 3.2 Gen 1 ports, one full-size HDMI 2.1 port, a microSD "
                    "card reader, and a 3.5mm combo headphone/mic jack. Dimensions: 344 x 238 x 15.9 mm; Weight: 1.48 kg."
                )),
            ],
            [
                ("Compatibility and Connectivity", (
                    "The AeroBook Ultra 15 ships with Windows 11 Home pre-installed and is certified compatible with Ubuntu 24.04 LTS "
                    "and Fedora Workstation for Linux developers. Through its two Thunderbolt 4 USB-C ports and HDMI 2.1 output, "
                    "the laptop drives up to three external 4K monitors simultaneously at 60Hz. It works seamlessly with standard "
                    "USB-C docking stations, Thunderbolt external GPUs, and 65W to 100W GaN USB-C chargers. Note that the laptop "
                    "is NOT water resistant; keep liquids away from the keyboard deck and air intake vents."
                )),
            ],
            [
                ("Usage Instructions and Care", (
                    "Always place the AeroBook Ultra 15 on a hard, flat surface during heavy workloads so the bottom intake vents "
                    "are never obstructed by blankets or pillows. Use the supplied 65W USB-C adapter or a certified USB-PD charger "
                    "connected to either left-side USB-C port. Clean the matte IPS display only with a dry or distilled-water-dampened "
                    "microfiber cloth; never spray cleaner directly onto the screen. To preserve long-term lithium battery health, "
                    "enable the 80 percent Smart Charge limit in the TechPro Control Center utility if you keep the laptop plugged in all day."
                )),
                ("Warranty and Support", (
                    "TechPro provides a 2 Years Manufacturer Warranty covering hardware defects in the motherboard, display panel, "
                    "SSD, keyboard, and power adapter. Battery capacity degradation below 70 percent within the first 12 months "
                    "is also covered. Accidental liquid spills, cracked LCD glass from impact, and damage caused by unauthorized "
                    "overclocking or third-party BIOS modification are excluded. Register your serial number at support.techpro-example.com "
                    "for priority express courier repair."
                )),
            ],
        ],
    },
    {
        "name": "NovaPhone X5 Smartphone",
        "slug": "novaphone-x5-smartphone",
        "brand": "NovaTech",
        "category": Product.CATEGORY_ELECTRONICS,
        "price": "699.99",
        "rating": "4.6",
        "review_count": 310,
        "warranty": "1 Year Limited Warranty",
        "short_description": "6.5-inch 120Hz OLED 5G smartphone with 50MP OIS triple camera, 256GB storage, and IP68 protection.",
        "pdf_filename": "NovaPhone_X5_Guide.pdf",
        "keywords": "phone, smartphone, mobile, 5g, novaphone, novatech, android",
        "icon_type": "phone",
        "accent": "#4338ca",
        "pages": [
            [
                ("Product Overview", (
                    "The NovaPhone X5 Smartphone blends flagship photography, vibrant 120Hz OLED visuals, and all-day 5G endurance "
                    "into a sleek satin-glass and recycled aluminum frame. Its 6.5-inch edge-to-edge display dynamically scales "
                    "refresh rates between 10Hz and 120Hz for silky scrolling and power savings. Protected front and back by "
                    "toughened CeramicShield glass, the NovaPhone X5 is engineered to withstand everyday drops, dust, and accidental "
                    "splashes while delivering clean, bloatware-free Android software with four years of guaranteed security updates."
                )),
            ],
            [
                ("Key Features and Specifications", (
                    "Camera System: 50MP main wide sensor with Optical Image Stabilization (OIS), 12MP 120-degree ultrawide lens, "
                    "and 10MP 3x optical telephoto lens capable of 4K 60fps HDR video recording. Processor & Memory: Octa-core 4nm "
                    "5G mobile platform paired with 12GB LPDDR5 RAM and 256GB UFS 3.1 internal storage. Display: 6.5-inch AMOLED "
                    "2400 x 1080 resolution, 1600 nits peak outdoor brightness, HDR10+ certified. Battery: 4800 mAh cell supporting "
                    "45W wired USB-C fast charging (0 to 70 percent in 30 minutes) and 15W Qi wireless charging. Water Resistance: "
                    "Rated IP68 for dust tightness and fresh water submersion up to 1.5 meters for 30 minutes."
                )),
            ],
            [
                ("Compatibility and Connectivity", (
                    "The NovaPhone X5 is factory unlocked and compatible with all major global 5G sub-6GHz and 4G LTE GSM/CDMA "
                    "carriers via dual Nano-SIM plus eSIM support. Wireless connectivity includes Wi-Fi 6E, Bluetooth 5.3, NFC for "
                    "tap-to-pay mobile wallets, and dual-frequency GPS/Galileo navigation. It pairs effortlessly with standard "
                    "USB-C headphones, Bluetooth 5.3 audio gear, Android Auto vehicle dashboards, and WearOS or BrandX smartwatches. "
                    "No 3.5mm headphone jack is built in; use Bluetooth audio or a USB-C DAC adapter."
                )),
            ],
            [
                ("Usage Instructions and Care", (
                    "Insert a Nano-SIM card using the included ejector pin into the bottom tray until flush, ensuring the rubber "
                    "gasket stays clean to preserve IP68 water resistance. Never charge the phone while the USB-C port is wet; "
                    "allow at least 2 hours of air drying after water exposure. Rinse gently with fresh tap water if exposed to "
                    "saltwater or pool chlorine, then pat dry with a lint-free cloth. Use a certified 45W USB-PD PPS charger for "
                    "optimal charging speed without overheating."
                )),
                ("Warranty and Support", (
                    "NovaTech covers the NovaPhone X5 Smartphone with a 1 Year Limited Warranty against hardware, display touch "
                    "digitizer, and internal component defects. Water damage resulting from cracked glass, tampered SIM seals, "
                    "or submersion deeper than 1.5 meters is not covered despite the IP68 rating. Contact support@novatech-example.com "
                    "or visit an authorized NovaTech service center with your IMEI number and receipt for warranty service."
                )),
            ],
        ],
    },
    {
        "name": "BrandX Smart Watch Pro",
        "slug": "brandx-smart-watch-pro",
        "brand": "BrandX",
        "category": Product.CATEGORY_ELECTRONICS,
        "price": "149.99",
        "rating": "4.6",
        "review_count": 120,
        "warranty": "1 Year Standard Warranty",
        "short_description": "AMOLED smartwatch with GPS, heart-rate and SpO2 tracking, Bluetooth calling, and 50m water resistance.",
        "pdf_filename": "BrandX_SmartWatch_Guide.pdf",
        "keywords": "smartwatch, smart watch, watch, brandx, pro, wearable, fitness",
        "icon_type": "watch",
        "accent": "#0b63e5",
        "pages": [
            [
                ("Product Overview", (
                    "The BrandX Smart Watch Pro is an everyday wellness and productivity wearable built around a crisp 1.43-inch "
                    "Always-On AMOLED touchscreen and a lightweight aerospace-grade aluminum frame. Designed to transition smoothly "
                    "from morning workouts to business meetings, it tracks heart rate, blood oxygen saturation (SpO2), sleep stages, "
                    "and over 100 workout profiles while keeping calls, texts, and calendar alerts right on your wrist. Its replaceable "
                    "22mm quick-release fluoroelastomer strap resists sweat and skin irritation during all-day wear."
                )),
            ],
            [
                ("Key Features and Specifications", (
                    "Display: 1.43-inch 466 x 466 circular AMOLED with hardened Gorilla-grade scratch-resistant glass and 1000 nits "
                    "brightness. Health & Fitness Sensors: Continuous optical heart-rate monitor, SpO2 sensor, 3-axis accelerometer, "
                    "gyroscope, barometer, and built-in dual-band GPS for phone-free outdoor run mapping. Connectivity: Bluetooth 5.2 "
                    "with built-in microphone and speaker for clear Bluetooth wrist calling. Battery Life: Up to 10 days of typical "
                    "daily use or 24 hours of continuous GPS tracking; magnetic pogo-pin charger refills the 410 mAh battery in 90 minutes."
                )),
            ],
            [
                ("Compatibility and Connectivity", (
                    "The BrandX Smart Watch Pro pairs with smartphones running Android 8.0 or newer and iOS 13.0 or newer via the "
                    "free BrandX Fit companion app. Workout summaries sync automatically with Apple Health, Google Fit, and Strava. "
                    "Bluetooth calling and music playback controls work on both Android and iOS devices, while quick text reply "
                    "templates are supported on Android phones. Standard 22mm third-party watch straps can be swapped in seconds "
                    "without tools."
                )),
            ],
            [
                ("Water Resistance, Usage and Warranty", (
                    "The BrandX Smart Watch Pro is water resistant up to 50 meters (5 ATM), making it suitable for swimming in "
                    "pools or shallow open water and everyday water sports. It also features a durable build with a scratch-resistant "
                    "display and sealed stainless steel side crown. However, do not wear the watch in hot showers, saunas, steam "
                    "rooms, or high-pressure scuba diving, as heat and soap can degrade waterproof gaskets. After swimming in "
                    "chlorinated or salt water, rinse the watch under clean fresh water and run the Drain Water speaker utility "
                    "in Settings. Warranty: Backed by a 1 Year Standard Warranty covering sensor, display, and battery manufacturing "
                    "defects; physical screen cracks and strap wear are excluded."
                )),
            ],
        ],
    },
    {
        "name": "TechPro Fitness Smartwatch",
        "slug": "techpro-fitness-smartwatch",
        "brand": "TechPro",
        "category": Product.CATEGORY_ELECTRONICS,
        "price": "99.99",
        "rating": "4.4",
        "review_count": 85,
        "warranty": "1 Year Limited Warranty",
        "short_description": "Slim fitness tracker smartwatch with 14-day battery, sleep insights, and 3 ATM water resistance.",
        "pdf_filename": "TechPro_Fitness_Smartwatch_Guide.pdf",
        "keywords": "smartwatch, smart watch, fitness watch, tracker, techpro",
        "icon_type": "watch_square",
        "accent": "#db2777",
        "pages": [
            [
                ("Product Overview", (
                    "The TechPro Fitness Smartwatch is an ultra-lightweight 32-gram health companion tailored for runners, gym-goers, "
                    "and first-time smartwatch owners. Featuring a contoured rose-gold or matte-black rectangular 1.65-inch HD "
                    "display and soft breathable silicone band, it fits comfortably even on smaller wrists during overnight sleep "
                    "tracking. Guided breathing exercises, sedentary reminders, and daily Readiness Scores help you balance training "
                    "intensity and recovery without overwhelming menus."
                )),
            ],
            [
                ("Key Features and Specifications", (
                    "Screen: 1.65-inch 348 x 442 TFT-LCD curved display with oleophobic anti-fingerprint coating. Battery Endurance: "
                    "Up to 14 days on a single charge with a 280 mAh cell and magnetic USB-A charging cradle. Fitness Features: "
                    "24/7 resting heart rate monitoring, step counter, calorie burn estimator, guided HIIT interval timers, and 60 "
                    "indoor/outdoor sport modes using connected smartphone GPS. Notifications: Incoming call vibration alerts, SMS "
                    "previews, weather forecasts, and remote smartphone camera shutter control."
                )),
            ],
            [
                ("Compatibility and Connectivity", (
                    "Connects via Bluetooth 5.1 Low Energy to iOS 12+ and Android 7.0+ smartphones through the TechPro Active app. "
                    "Supports automatic cloud backup of step history and sleep trends, plus export to Strava and Google Health Connect. "
                    "Note that this model does not include an onboard speaker for voice calls or standalone Wi-Fi; it relies on your "
                    "paired phone within 10 meters for GPS routing and notifications."
                )),
            ],
            [
                ("Water Resistance, Usage and Warranty", (
                    "Rated 3 ATM (30 meters) water resistant, the TechPro Fitness Smartwatch safely handles handwashing, sweat, "
                    "and rain showers. It is NOT recommended for lap swimming, diving, or prolonged water submersion. Wear the band "
                    "one finger-width above your wrist bone during workouts for accurate optical heart-rate readings, and wipe the "
                    "charging contacts dry before placing the watch on its magnetic dock. Warranty: Covered by a 1 Year Limited "
                    "Warranty from TechPro against hardware and charging defects."
                )),
            ],
        ],
    },
    {
        "name": "BrandX Outdoor Smart Watch",
        "slug": "brandx-outdoor-smart-watch",
        "brand": "BrandX",
        "category": Product.CATEGORY_ELECTRONICS,
        "price": "129.99",
        "rating": "4.5",
        "review_count": 75,
        "warranty": "2 Years Rugged Warranty",
        "short_description": "Rugged MIL-STD outdoor smartwatch with altimeter, compass, dual-band GPS, and 10 ATM waterproofing.",
        "pdf_filename": "BrandX_Outdoor_Watch_Guide.pdf",
        "keywords": "smartwatch, smart watch, outdoor watch, rugged, brandx, hiking, gps",
        "icon_type": "watch_rugged",
        "accent": "#1f2937",
        "pages": [
            [
                ("Product Overview", (
                    "Engineered for trail hikers, cyclists, and backcountry adventurers, the BrandX Outdoor Smart Watch combines "
                    "MIL-STD-810H shock resistance with a reinforced polymer bezel and raised stainless steel guard ring. "
                    "Four textured physical side buttons ensure reliable navigation even while wearing winter gloves or in heavy rain "
                    "when touchscreens become tricky. Integrated topographic breadcrumb routing helps you retrace your steps safely "
                    "on unfamiliar trails."
                )),
            ],
            [
                ("Key Features and Specifications", (
                    "Display: 1.39-inch sunlight-readable transflective MIP + AMOLED hybrid display protected by sapphire-coated crystal. "
                    "Navigation Suite: Multi-GNSS (GPS, GLONASS, Galileo), 3-axis digital compass, barometric altimeter with storm "
                    "pressure alerts, and ambient temperature thermometer. Battery: 500 mAh high-density battery offering up to 18 days "
                    "in smartwatch mode or 40 hours in continuous GPS tracking mode. Operating Temperature: -20 degrees Celsius to "
                    "+55 degrees Celsius."
                )),
            ],
            [
                ("Compatibility and Connectivity", (
                    "Pairs via Bluetooth 5.3 with Android 9.0+ and iOS 14.0+ phones using the BrandX Trail app, allowing you to "
                    "import GPX trail routes directly to the watch memory before heading off-grid. Supports external ANT+ and "
                    "Bluetooth chest-strap heart-rate monitors as well as cycling cadence sensors. Offline waypoint storage holds "
                    "up to 50 trail maps directly on the watch."
                )),
            ],
            [
                ("Water Resistance, Usage and Warranty", (
                    "The BrandX Outdoor Smart Watch boasts 10 ATM (100 meters) water resistance, making it safe for open-water "
                    "swimming, kayaking, snorkeling, and heavy mountain downpours. Before a multi-day hike, calibrate the barometric "
                    "altimeter at a known trailhead elevation for maximum accuracy. Clean mud from the pressure sensor port with "
                    "clean fresh water and never poke the port with sharp objects. Warranty: Includes a 2 Years Rugged Warranty "
                    "covering seal failures, sensor malfunctions, and button switches under harsh outdoor conditions."
                )),
            ],
        ],
    },
    {
        "name": "ChargeMax 65W USB-C GaN Charger",
        "slug": "chargemax-65w-gan-charger",
        "brand": "BrandX",
        "category": Product.CATEGORY_ACCESSORIES,
        "price": "39.99",
        "rating": "4.5",
        "review_count": 190,
        "warranty": "18 Months Replacement Warranty",
        "short_description": "Compact 3-port 65W Gallium Nitride fast wall charger for laptops, phones, and tablets.",
        "pdf_filename": "ChargeMax_65W_Charger_Guide.pdf",
        "keywords": "charger, laptop charger, usb-c, gan, power adapter, 65w, accessory, brandx",
        "icon_type": "charger",
        "accent": "#0284c7",
        "pages": [
            [
                ("Product Overview", (
                    "The ChargeMax 65W USB-C GaN Charger uses next-generation Gallium Nitride semiconductors to pack full laptop "
                    "charging power into an adapter half the size of traditional silicon bricks. Foldable AC prongs make it pocket "
                    "friendly for daily commuters and international travelers, eliminating the need to carry separate bricks for "
                    "your laptop, smartphone, wireless headphones, and smartwatch."
                )),
            ],
            [
                ("Key Features and Specifications", (
                    "Ports: Two USB-C Power Delivery 3.0 (PPS) ports and one USB-A Quick Charge 3.0 port. Power Distribution: "
                    "Single USB-C1 output delivers up to 65W (20V/3.25A), enough to charge an ultrabook at full speed. When charging "
                    "two devices simultaneously, output intelligently splits to 45W + 20W; with all three ports active, power allocates "
                    "45W + 15W shared. Built-in thermal sensors monitor temperature 100 times per second alongside over-voltage, "
                    "short-circuit, and surge protection. Input: 100-240V AC 50/60Hz worldwide voltage."
                )),
            ],
            [
                ("Compatibility and Connectivity", (
                    "Universally compatible with USB-C laptops (including the AeroBook Ultra 15, MacBook Air/Pro, Dell XPS, ThinkPad), "
                    "5G smartphones (NovaPhone X5, iPhone, Galaxy), tablets, handheld consoles, and USB-powered accessories such as "
                    "the SoundWave Pro ANC Headphones and BrandX smartwatches. For full 65W output, always use a certified 3A or 5A "
                    "USB-C to USB-C e-marked cable."
                )),
            ],
            [
                ("Usage Instructions and Warranty", (
                    "Unfold the AC prongs fully and plug securely into a standard wall outlet before connecting charging cables. "
                    "Warmth up to 55 degrees Celsius under sustained 65W laptop load is normal for compact GaN adapters. Keep the "
                    "charger away from moisture and never cover it with bedding or heavy bags while charging. Warranty: Backed by "
                    "BrandX's 18 Months Replacement Warranty covering electrical faults, prong hinge failure, and sudden power loss."
                )),
            ],
        ],
    },
    {
        "name": "TechPro Ergonomic Laptop Stand",
        "slug": "techpro-ergonomic-laptop-stand",
        "brand": "TechPro",
        "category": Product.CATEGORY_ACCESSORIES,
        "price": "49.99",
        "rating": "4.7",
        "review_count": 98,
        "warranty": "3 Years Structural Warranty",
        "short_description": "Adjustable anodized aluminum riser stand for 11 to 17-inch laptops with open cooling design.",
        "pdf_filename": "TechPro_Laptop_Stand_Guide.pdf",
        "keywords": "laptop stand, stand, desk accessory, riser, ergonomic, techpro",
        "icon_type": "stand",
        "accent": "#475569",
        "pages": [
            [
                ("Product Overview", (
                    "The TechPro Ergonomic Laptop Stand elevates your laptop screen up to eye level, reducing neck strain and "
                    "upper-back slouching during full workdays. Machined from solid 4mm aircraft-grade aluminum alloy with reinforced "
                    "dual-axis tension hinges, it supports heavy workstations without wobble while folding completely flat to slip "
                    "into a backpack sleeve."
                )),
            ],
            [
                ("Key Features and Specifications", (
                    "Height Range: Stepless adjustment from 5 cm to 24 cm elevation above the desk surface. Tilt Angle: 0 to 45 degrees. "
                    "Load Capacity: Rated up to 10 kg (22 lbs), firmly supporting 11-inch to 17.3-inch laptops and drawing tablets. "
                    "Thermal Design: Cutout open-frame deck exposes the bottom intake vents of your laptop to natural airflow, lowering "
                    "CPU temperatures by up to 5 degrees Celsius compared to flat desk placement. Non-slip silicone pads line both "
                    "the top tray and bottom base to prevent scratches."
                )),
            ],
            [
                ("Compatibility and Connectivity", (
                    "Compatible with all laptops from 11 to 17.3 inches, including the AeroBook Ultra 15, MacBook Pro 16, gaming "
                    "laptops, iPad Pro tablets, and portable monitors. For optimal ergonomics when raised above 12 cm, pair the stand "
                    "with an external wireless keyboard and mouse connected to your laptop."
                )),
            ],
            [
                ("Usage Instructions and Warranty", (
                    "Place the stand on a level desk, lift the top plate with both hands to your desired eye height, and verify "
                    "the front lip hooks securely hold your laptop edge. Use the included Allen hex wrench to tighten or loosen "
                    "hinge resistance if needed over years of travel. Clean with a damp cloth. Warranty: Covered by a 3 Years "
                    "Structural Warranty against hinge loosening, metal fatigue, or silicone pad detachment."
                )),
            ],
        ],
    },
    {
        "name": "PureAir HEPA Smart Air Purifier",
        "slug": "pureair-hepa-smart-air-purifier",
        "brand": "PureHome",
        "category": Product.CATEGORY_HOME,
        "price": "179.99",
        "rating": "4.6",
        "review_count": 164,
        "warranty": "2 Years Manufacturer Warranty",
        "short_description": "True H13 HEPA smart air purifier covering 450 sq ft with PM2.5 sensor, whisper Sleep Mode, and Wi-Fi app.",
        "pdf_filename": "PureAir_Smart_Purifier_Guide.pdf",
        "keywords": "air purifier, hepa, purifier, pureair, purehome, home, filter",
        "icon_type": "purifier",
        "accent": "#059669",
        "pages": [
            [
                ("Product Overview", (
                    "The PureAir HEPA Smart Air Purifier delivers clean indoor air for bedrooms, nurseries, and home offices up to "
                    "450 square feet. Using a 360-degree cylindrical intake and brushless DC motor, it refreshes room air up to four "
                    "times per hour while consuming minimal electricity. An illuminated top LED air-quality ring shifts smoothly from "
                    "green to amber or red based on real-time laser PM2.5 dust readings."
                )),
            ],
            [
                ("Key Features and Specifications", (
                    "Filtration System: 3-stage cartridge combining a washable pre-filter for pet hair, a Medical-Grade True H13 HEPA "
                    "layer capturing 99.97 percent of particles down to 0.3 microns (pollen, dust mites, smoke), and an activated "
                    "carbon pellet core for cooking odors and VOCs. Noise Level: Ultra-quiet 22 dBA in Sleep Mode (lights auto-dim) "
                    "up to 50 dBA on Turbo Speed. CADR Rating: 260 CFM (440 m3/h). Power Draw: 4W to 38W Energy Star certified."
                )),
            ],
            [
                ("Compatibility and Connectivity", (
                    "Connects over 2.4 GHz Wi-Fi to the PureHome mobile app (iOS 13+ and Android 8+) for remote fan scheduling, "
                    "filter life percentage tracking, and automated air-quality alerts. Voice control works natively with Amazon Alexa "
                    "and Google Home routines. Replacement filters (Model PA-F13) snap into the twist-off base and last 6 to 8 months "
                    "under continuous daily operation."
                )),
            ],
            [
                ("Usage Instructions and Warranty", (
                    "Before turning on for the first time, unscrew the bottom cover and remove the protective plastic bag from the "
                    "HEPA filter cylinder! Place the unit at least 30 cm away from walls and curtains for unobstructed airflow. "
                    "Vacuum the outer mesh pre-filter monthly, and never wash the white True H13 HEPA paper with water. Hold the "
                    "Filter Reset button for 3 seconds after installing a fresh cartridge. Warranty: 2 Years Manufacturer Warranty "
                    "covering motor, laser PM2.5 sensor, and Wi-Fi control board defects."
                )),
            ],
        ],
    },
    {
        "name": "LumiDesk Smart LED Lamp",
        "slug": "lumidesk-smart-led-lamp",
        "brand": "PureHome",
        "category": Product.CATEGORY_HOME,
        "price": "59.99",
        "rating": "4.3",
        "review_count": 62,
        "warranty": "1 Year Limited Warranty",
        "short_description": "Flicker-free CRI 95+ smart desk lamp with tunable 2700K-6500K color temperature and wireless charging base.",
        "pdf_filename": "LumiDesk_Smart_Lamp_Guide.pdf",
        "keywords": "lamp, desk lamp, led, light, lumidesk, purehome, home",
        "icon_type": "lamp",
        "accent": "#d97706",
        "pages": [
            [
                ("Product Overview", (
                    "The LumiDesk Smart LED Lamp illuminates your workspace with natural, eye-friendly CRI 95+ full-spectrum light "
                    "that eliminates harsh glare and invisible screen flicker. Its dual-jointed matte aluminum arm pivots smoothly "
                    "over monitors or drafting pads, while the weighted base integrates a 10W Qi wireless charging pad for your "
                    "smartphone or earbuds."
                )),
            ],
            [
                ("Key Features and Specifications", (
                    "Brightness: Up to 800 lumens with 5-level stepless touch dimming. Color Temperature: Tunable from warm relaxing "
                    "2700K amber to crisp 6500K daylight focus mode. Auto-Dimming Ambient Sensor: Automatically adjusts lamp brightness "
                    "as sunlight changes throughout the day. Wireless Charging Pad: 10W Qi standard pad built into the base plus a "
                    "rear 5V/1A USB-A port for reading accessories. Rated LED lifespan: 50,000 hours."
                )),
            ],
            [
                ("Compatibility and Connectivity", (
                    "Connects via 2.4 GHz Wi-Fi and Bluetooth to the PureHome app, Apple HomeKit, Google Assistant, and Amazon Alexa "
                    "for hands-free brightness presets and bedtime fade-out timers. The 10W Qi base pad works with Qi-enabled phones "
                    "such as the NovaPhone X5 and iPhones through cases up to 4mm thick (remove metal magnetic rings before charging)."
                )),
            ],
            [
                ("Usage Instructions and Warranty", (
                    "Connect the included 24W DC power adapter to the rear port of the base. Tap the touch slider to power on, slide "
                    "for brightness, and tap the Sun icon to switch color temperature presets (Reading, Study, Relax). Avoid bending "
                    "the arm hinge past its 160-degree mechanical stops. Clean with a soft dry cloth and keep away from water. "
                    "Warranty: Covered by a 1 Year Limited Warranty from PureHome against LED driver, touch panel, and Qi coil faults."
                )),
            ],
        ],
    },
]


SVG_TEMPLATES = {
    "headphones": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 200">
  <rect width="240" height="200" rx="16" fill="#f1f5f9"/>
  <path d="M60 112 C60 65, 180 65, 180 112" fill="none" stroke="{accent}" stroke-width="14" stroke-linecap="round"/>
  <rect x="44" y="102" width="30" height="54" rx="14" fill="#1e293b"/>
  <rect x="166" y="102" width="30" height="54" rx="14" fill="#1e293b"/>
  <rect x="66" y="108" width="12" height="42" rx="6" fill="#64748b"/>
  <rect x="162" y="108" width="12" height="42" rx="6" fill="#64748b"/>
</svg>""",
    "laptop": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 200">
  <rect width="240" height="200" rx="16" fill="#f1f5f9"/>
  <rect x="46" y="42" width="148" height="96" rx="8" fill="#1e293b"/>
  <rect x="54" y="50" width="132" height="80" rx="4" fill="{accent}"/>
  <circle cx="120" cy="90" r="18" fill="#ffffff" fill-opacity="0.2"/>
  <path d="M28 142 L212 142 L222 156 L18 156 Z" fill="#94a3b8"/>
  <rect x="98" y="145" width="44" height="5" rx="2" fill="#475569"/>
</svg>""",
    "phone": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 200">
  <rect width="240" height="200" rx="16" fill="#f1f5f9"/>
  <rect x="82" y="26" width="76" height="148" rx="14" fill="#1e293b"/>
  <rect x="88" y="34" width="64" height="132" rx="10" fill="{accent}"/>
  <rect x="108" y="38" width="24" height="5" rx="2.5" fill="#1e293b"/>
  <circle cx="120" cy="100" r="20" fill="#ffffff" fill-opacity="0.22"/>
</svg>""",
    "watch": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 200">
  <rect width="240" height="200" rx="16" fill="#f8fafc"/>
  <rect x="96" y="22" width="48" height="156" rx="10" fill="#1e293b"/>
  <circle cx="120" cy="100" r="44" fill="#334155"/>
  <circle cx="120" cy="100" r="36" fill="#0f172a"/>
  <circle cx="120" cy="100" r="24" fill="none" stroke="{accent}" stroke-width="4"/>
  <text x="120" y="105" text-anchor="middle" fill="#ffffff" font-family="Arial" font-size="14" font-weight="bold">10:09</text>
</svg>""",
    "watch_square": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 200">
  <rect width="240" height="200" rx="16" fill="#f8fafc"/>
  <rect x="96" y="20" width="48" height="160" rx="12" fill="#f3d1c6"/>
  <rect x="82" y="56" width="76" height="88" rx="18" fill="#d4a395"/>
  <rect x="88" y="62" width="64" height="76" rx="14" fill="#0f172a"/>
  <circle cx="120" cy="96" r="16" fill="none" stroke="{accent}" stroke-width="4"/>
  <text x="120" y="126" text-anchor="middle" fill="#e2e8f0" font-family="Arial" font-size="11" font-weight="bold">8,420</text>
</svg>""",
    "watch_rugged": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 200">
  <rect width="240" height="200" rx="16" fill="#f8fafc"/>
  <rect x="94" y="18" width="52" height="164" rx="8" fill="#111827"/>
  <circle cx="120" cy="100" r="48" fill="#374151"/>
  <circle cx="120" cy="100" r="38" fill="#030712"/>
  <path d="M120 72 L120 100 L140 110" fill="none" stroke="#f97316" stroke-width="4" stroke-linecap="round"/>
  <rect x="166" y="82" width="8" height="14" rx="2" fill="#4b5563"/>
  <rect x="166" y="106" width="8" height="14" rx="2" fill="#4b5563"/>
</svg>""",
    "charger": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 200">
  <rect width="240" height="200" rx="16" fill="#f1f5f9"/>
  <rect x="76" y="48" width="88" height="104" rx="14" fill="#1e293b"/>
  <rect x="98" y="72" width="44" height="12" rx="6" fill="{accent}"/>
  <rect x="98" y="96" width="44" height="12" rx="6" fill="{accent}"/>
  <rect x="98" y="120" width="44" height="12" rx="6" fill="#64748b"/>
  <text x="120" y="65" text-anchor="middle" fill="#e2e8f0" font-family="Arial" font-size="11" font-weight="bold">65W GaN</text>
</svg>""",
    "stand": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 200">
  <rect width="240" height="200" rx="16" fill="#f1f5f9"/>
  <path d="M56 154 L184 154" stroke="#64748b" stroke-width="10" stroke-linecap="round"/>
  <path d="M90 150 L132 86" stroke="#94a3b8" stroke-width="12" stroke-linecap="round"/>
  <path d="M62 72 L178 106" stroke="{accent}" stroke-width="12" stroke-linecap="round"/>
</svg>""",
    "purifier": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 200">
  <rect width="240" height="200" rx="16" fill="#f1f5f9"/>
  <rect x="80" y="34" width="80" height="134" rx="18" fill="#ffffff" stroke="#cbd5e1" stroke-width="3"/>
  <ellipse cx="120" cy="48" rx="28" ry="8" fill="{accent}"/>
  <rect x="94" y="92" width="52" height="58" rx="6" fill="#e2e8f0"/>
  <circle cx="120" cy="70" r="6" fill="{accent}"/>
</svg>""",
    "lamp": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 200">
  <rect width="240" height="200" rx="16" fill="#f1f5f9"/>
  <ellipse cx="120" cy="158" rx="46" ry="12" fill="#334155"/>
  <path d="M120 154 L88 94 L148 56" fill="none" stroke="#475569" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
  <rect x="132" y="46" width="46" height="14" rx="7" fill="{accent}"/>
  <polygon points="138,60 172,60 186,110 124,110" fill="#fef3c7" fill-opacity="0.7"/>
</svg>""",
}


def build_product_pdf(pdf_path: Path, product_info: dict):
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        rightMargin=54,
        leftMargin=54,
        topMargin=54,
        bottomMargin=54,
        title=f"{product_info['name']} Product Guide",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "GuideTitle",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=6,
    )
    meta_style = ParagraphStyle(
        "GuideMeta",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#475569"),
        spaceAfter=18,
    )
    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#1d4ed8"),
        spaceBefore=8,
        spaceAfter=8,
    )
    body_style = ParagraphStyle(
        "GuideBody",
        parent=styles["Normal"],
        fontSize=11,
        leading=17,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=12,
    )

    story = []
    pages = product_info["pages"]
    for idx, sections in enumerate(pages):
        if idx == 0:
            story.append(Paragraph(f"{product_info['name']} — Product Guide", title_style))
            story.append(
                Paragraph(
                    f"Brand: {product_info['brand']} | Category: {product_info['category']} | "
                    f"Warranty: {product_info['warranty']}",
                    meta_style,
                )
            )
        else:
            story.append(
                Paragraph(
                    f"{product_info['name']} — Official Documentation (Page {idx + 1})",
                    meta_style,
                )
            )

        for sec_i, (section_title, body_text) in enumerate(sections):
            story.append(Paragraph(f"SECTION: {section_title}", section_style))
            story.append(Paragraph(body_text, body_style))
            story.append(Spacer(1, 8))

        if idx == 0:
            story.append(Paragraph("SECTION: Pricing and Store Listing", section_style))
            story.append(
                Paragraph(
                    f"Retail Price, Customer Rating, and Availability for {product_info['name']}: "
                    "Current retail price, cost, star rating, and verified customer review counts are maintained "
                    "in the official ShopAssist product database listing alongside this guide.",
                    body_style,
                )
            )
            story.append(Spacer(1, 8))

        if idx < len(pages) - 1:
            story.append(PageBreak())

    doc.build(story)


def build_product_image(img_path: Path, icon_type: str, accent: str):
    img_path.parent.mkdir(parents=True, exist_ok=True)
    svg_content = SVG_TEMPLATES[icon_type].format(accent=accent)
    img_path.write_text(svg_content, encoding="utf-8")


class Command(BaseCommand):
    help = "Seed 10 fictional products, placeholder images, and multi-page PDF product guides."

    def handle(self, *args, **options):
        media_root = Path(settings.MEDIA_ROOT)
        guides_dir = media_root / "guides"
        images_dir = media_root / "images"

        created_count = 0
        updated_count = 0

        for item in PRODUCTS_DATA:
            img_filename = f"{item['slug']}.svg"
            img_path = images_dir / img_filename
            build_product_image(img_path, item["icon_type"], item["accent"])

            pdf_rel = f"guides/{item['pdf_filename']}"
            pdf_path = guides_dir / item["pdf_filename"]
            build_product_pdf(pdf_path, item)

            defaults = {
                "name": item["name"],
                "brand": item["brand"],
                "category": item["category"],
                "price": item["price"],
                "rating": item["rating"],
                "review_count": item["review_count"],
                "warranty": item["warranty"],
                "short_description": item["short_description"],
                "image_url": f"/media/images/{img_filename}",
                "pdf_file": pdf_rel,
                "keywords": item["keywords"],
            }
            _, created = Product.objects.update_or_create(
                slug=item["slug"], defaults=defaults
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded products successfully: {created_count} created, {updated_count} updated "
                f"(Total: {Product.objects.count()})."
            )
        )
