export interface Destination {
  slug: string;
  name: string;
  region: string;
  category: "Imperial Cities" | "Desert" | "Mountains" | "Coast";
  tagline: string;
  overview: string;
  suggestedDuration: string;
  highlights: string[];
  thingsToDo: string[];
  travelTips: string[];
  image: string;
  palette: string;
}

export interface Experience {
  slug: string;
  title: string;
  city: string;
  category: "Culture & Heritage" | "Adventure" | "Desert" | "Gastronomy" | "Nature" | "Wellness";
  duration: string;
  summary: string;
  description: string;
  bookingMode: "Informational" | "Request to book (Phase 6–7)";
  indicativeNote: string;
  image: string;
  palette: string;
}

export interface SampleItinerary {
  id: string;
  title: string;
  duration: string;
  route: string[];
  profile: string;
  summary: string;
}

export const DESTINATIONS: Destination[] = [
  {
    slug: "marrakech",
    name: "Marrakech",
    region: "Marrakech-Safi",
    category: "Imperial Cities",
    tagline: "Rose-walled medina, quiet courtyard riads, and Atlas horizons.",
    overview:
      "Marrakech blends centuries-old medina craft with contemporary dining, gardens, and effortless access to the High Atlas Mountains and Agafay Desert.",
    suggestedDuration: "3–4 days",
    highlights: ["Historic Medina & Jemaa el-Fnaa", "Traditional riads", "Majorelle & historic gardens", "Gateway to the High Atlas"],
    thingsToDo: ["Guided medina walk with a licensed local guide", "Traditional hammam & wellness afternoon", "Sunset rooftop dinner", "Day trip to Atlas valleys or Agafay"],
    travelTips: ["Spring and autumn offer the mildest walking temperatures.", "Book licensed guides for deeper historical context in the medina."],
    image: "/images/marrakech.jpg",
    palette: "linear-gradient(145deg, #8e3523 0%, #c45c3e 55%, #d6a45b 100%)",
  },
  {
    slug: "fes",
    name: "Fes",
    region: "Fes-Meknes",
    category: "Imperial Cities",
    tagline: "Morocco's living artisan capital and intellectual heart.",
    overview:
      "Fes el-Bali is one of the world's largest car-free urban medinas, renowned for ceramics, leatherwork, scholarly heritage, and refined Fassi cuisine.",
    suggestedDuration: "2–3 days",
    highlights: ["Fes el-Bali UNESCO medina", "Artisan tanneries & zellige studios", "Historic madrasas", "Culinary workshops"],
    thingsToDo: ["Explore artisan quarters by foot", "Join a Fassi cooking class", "Admire panoramic views from Merenid Tombs"],
    travelTips: ["Comfortable walking shoes are essential for sloped cobblestone alleys.", "Early mornings offer calm light across the medina."],
    image: "/images/fes.jpg",
    palette: "linear-gradient(145deg, #10212b 0%, #1d4958 55%, #c9973e 100%)",
  },
  {
    slug: "chefchaouen",
    name: "Chefchaouen",
    region: "Tanger-Tetouan-Al Hoceima",
    category: "Mountains",
    tagline: "Indigo-washed alleyways tucked into the Rif Mountains.",
    overview:
      "Chefchaouen invites slow wandering through blue-painted lanes, woven wool workshops, and scenic mountain trails.",
    suggestedDuration: "2 days",
    highlights: ["Blue Medina lanes", "Rif Mountain hikes", "Local weaving workshops", "Sunset viewpoints"],
    thingsToDo: ["Walk the old medina early in the morning", "Hike toward the Spanish Mosque viewpoint", "Sample mountain goat cheese and mint tea"],
    travelTips: ["Respect residents' doorways and ask before photographing locals.", "Evenings in the mountains can cool down quickly."],
    image: "/images/chefchaouen.jpg",
    palette: "linear-gradient(145deg, #163d4f 0%, #2f7f82 55%, #7bb5b8 100%)",
  },
  {
    slug: "essaouira",
    name: "Essaouira",
    region: "Marrakech-Safi",
    category: "Coast",
    tagline: "Atlantic ramparts, artisan marquetry, and coastal winds.",
    overview:
      "A relaxed seaside medina known for fortified stone walls, thriving music culture, fresh Atlantic seafood, and steady wind for water sports.",
    suggestedDuration: "2–3 days",
    highlights: ["Historic sea ramparts", "Working fishing port", "Thuya woodcraft", "Kitesurfing & wind sports"],
    thingsToDo: ["Stroll the Skala de la Ville", "Browse independent art galleries", "Enjoy fresh grilled seafood near the port"],
    travelTips: ["Bring a light windbreaker even in warm months.", "Ideal pairing with a Marrakech stay (approx. 2.5–3 hours by road)."],
    image: "/images/essaouira.jpg",
    palette: "linear-gradient(145deg, #123640 0%, #2a6c75 60%, #e2d3ba 100%)",
  },
  {
    slug: "sahara-merzouga",
    name: "Sahara & Merzouga",
    region: "Draa-Tafilalet",
    category: "Desert",
    tagline: "Sweeping Erg Chebbi dunes under vast desert skies.",
    overview:
      "The southeastern gateway to the Moroccan Sahara offers golden dunes, quiet desert camps, dramatic sunrises, and dark skies ideal for stargazing.",
    suggestedDuration: "2 days (plus transit)",
    highlights: ["Erg Chebbi sand dunes", "Overnight desert camps", "Sunrise & sunset treks", "Desert stargazing"],
    thingsToDo: ["Private 4x4 or camel trek into the dunes", "Evening acoustic music around camp", "Early morning climb for sunrise"],
    travelTips: ["Pack layers — desert nights can be surprisingly cold.", "Plan realistic overland travel times from Marrakech or Fes."],
    image: "/images/sahara-merzouga.jpg",
    palette: "linear-gradient(145deg, #6e2f1f 0%, #b84a32 45%, #d9aa55 100%)",
  },
  {
    slug: "atlas-mountains",
    name: "Atlas Mountains",
    region: "Marrakech-Safi / Draa-Tafilalet",
    category: "Mountains",
    tagline: "Terraced Amazigh valleys, crisp air, and dramatic passes.",
    overview:
      "Rising south of Marrakech, the High Atlas offers serene mountain lodges, day hikes through walnut groves, and deep Amazigh hospitality.",
    suggestedDuration: "1–3 days",
    highlights: ["Ourika & Imlil valleys", "High-altitude passes", "Amazigh village hospitality", "Day & multi-day treks"],
    thingsToDo: ["Guided valley walk with lunch", "Scenic drive over mountain passes", "Quiet overnight stay in a mountain lodge"],
    travelTips: ["Weather shifts rapidly with elevation — bring sturdy shoes and a jacket."],
    image: "/images/atlas-mountains.jpg",
    palette: "linear-gradient(145deg, #273730 0%, #5b6e52 55%, #c9973e 100%)",
  },
  {
    slug: "agafay",
    name: "Agafay Desert",
    region: "Marrakech-Safi",
    category: "Desert",
    tagline: "Sculpted stone desert less than an hour from Marrakech.",
    overview:
      "When time doesn't permit the long drive to Merzouga, Agafay delivers dramatic rocky plateaus, golden sunsets, and serene camp dining close to the city.",
    suggestedDuration: "1 evening or 1 night",
    highlights: ["Close to Marrakech", "Rocky desert plateaus", "Candlelit camp dinners", "Atlas backdrop"],
    thingsToDo: ["Late-afternoon desert escape", "Outdoor dinner under the stars", "Optional quad or camel outing"],
    travelTips: ["Agafay is a stone desert (reg), not tall sand dunes — ideal for shorter trips."],
    image: "/images/agafay.jpg",
    palette: "linear-gradient(145deg, #4b392c 0%, #8f6241 55%, #d7ba8a 100%)",
  },
];

export const EXPERIENCES: Experience[] = [
  {
    slug: "marrakech-medina-heritage-walk",
    title: "Medina Heritage & Artisan Walk",
    city: "Marrakech",
    category: "Culture & Heritage",
    duration: "3–4 hours",
    summary: "Trace historic courtyards, fondouks, and craft workshops with local context.",
    description:
      "An unhurried introduction to Marrakech's architectural layers, hidden workshops, and neighborhood history. Live guide availability and pricing are verified during booking phases.",
    bookingMode: "Request to book (Phase 6–7)",
    indicativeNote: "Informational preview — live pricing & availability coming with supplier integrations.",
    image: "/images/marrakech.jpg",
    palette: "linear-gradient(135deg, #8e3523, #c9973e)",
  },
  {
    slug: "sahara-dune-stargazing",
    title: "Sahara Sunset & Stargazing Camp",
    city: "Merzouga",
    category: "Desert",
    duration: "Overnight",
    summary: "Experience golden-hour dunes, quiet hospitality, and clear desert skies.",
    description:
      "Pair an overland journey across the Draa or Ziz valleys with an overnight desert stay under minimal light pollution.",
    bookingMode: "Request to book (Phase 6–7)",
    indicativeNote: "Informational preview — live camp availability verified before any booking.",
    image: "/images/sahara-merzouga.jpg",
    palette: "linear-gradient(135deg, #6e2f1f, #d9aa55)",
  },
  {
    slug: "fassi-culinary-workshop",
    title: "Fassi Culinary & Market Workshop",
    city: "Fes",
    category: "Gastronomy",
    duration: "4 hours",
    summary: "Explore seasonal spice stalls and cook classic Moroccan dishes.",
    description:
      "Discover how saffron, preserved lemon, and slow-cooked aromatics define Fes's culinary reputation.",
    bookingMode: "Informational",
    indicativeNote: "Discovery entry — connect with MOROOVA concierge to add to your draft trip.",
    image: "/images/fes.jpg",
    palette: "linear-gradient(135deg, #10212b, #b84a32)",
  },
  {
    slug: "atlas-valley-day-hike",
    title: "High Atlas Valley Hike",
    city: "Atlas Mountains",
    category: "Adventure",
    duration: "Full day",
    summary: "Follow terraced trails through walnut groves and mountain passes.",
    description:
      "A refreshing escape from the city into crisp alpine air, scenic ridges, and warm Amazigh hospitality.",
    bookingMode: "Request to book (Phase 6–7)",
    indicativeNote: "Route difficulty and seasonal conditions confirmed before departure.",
    image: "/images/atlas-mountains.jpg",
    palette: "linear-gradient(135deg, #273730, #5b6e52)",
  },
  {
    slug: "traditional-hammam-ritual",
    title: "Traditional Hammam & Wellness Ritual",
    city: "Marrakech",
    category: "Wellness",
    duration: "2 hours",
    summary: "Unwind with steam, black soap, and argan-oil relaxation.",
    description:
      "Choose between authentic neighborhood bathhouses or tranquil boutique spa sanctuaries tailored to your comfort level.",
    bookingMode: "Informational",
    indicativeNote: "Preference note saved to your profile — never auto-booked without approval.",
    image: "/images/agafay.jpg",
    palette: "linear-gradient(135deg, #163d4f, #2f7f82)",
  },
  {
    slug: "essaouira-coastal-escape",
    title: "Atlantic Coast & Ramparts Escape",
    city: "Essaouira",
    category: "Nature",
    duration: "Full day",
    summary: "Ocean breezes, fortified stone walls, and relaxed port-side dining.",
    description:
      "Slow the pace along Morocco's Atlantic edge with galleries, woodcraft, and sea views.",
    bookingMode: "Informational",
    indicativeNote: "Discovery entry — add to a multi-city itinerary in /concierge.",
    image: "/images/essaouira.jpg",
    palette: "linear-gradient(135deg, #123640, #2f7f82)",
  },
];

export const SAMPLE_ITINERARIES: SampleItinerary[] = [
  {
    id: "sample-imperial-desert",
    title: "Imperial Cities & Sahara Highlights",
    duration: "7 days",
    route: ["Marrakech", "Atlas Mountains", "Sahara & Merzouga", "Fes"],
    profile: "Couples & First-Time Visitors",
    summary: "A balanced curated sample pairing medina heritage with one unforgettable night under desert stars.",
  },
  {
    id: "sample-coast-medina",
    title: "Medina, Mountains & Atlantic Breeze",
    duration: "5 days",
    route: ["Marrakech", "Agafay", "Essaouira"],
    profile: "Short Escape & Food Lovers",
    summary: "Minimal transit time combining rose-walled riads, a stone-desert evening, and fresh coastal calm.",
  },
  {
    id: "sample-north-blue",
    title: "Northern Heritage & Blue Lanes",
    duration: "5 days",
    route: ["Fes", "Chefchaouen"],
    profile: "Culture & Photography",
    summary: "Explore artisan workshops in Fes el-Bali before unwinding in the Rif Mountains of Chefchaouen.",
  },
];

export function findDestination(slug: string): Destination | undefined {
  return DESTINATIONS.find((d) => d.slug === slug);
}

export function findExperience(slug: string): Experience | undefined {
  return EXPERIENCES.find((e) => e.slug === slug);
}
