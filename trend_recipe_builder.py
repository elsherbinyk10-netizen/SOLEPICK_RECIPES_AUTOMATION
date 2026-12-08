"""Create conservative, complete recipe candidates from recognizable live food trends.

Only explicit, pre-authored recipe patterns are generated. Generic trend phrases are
never turned into invented recipes. Candidates still pass the normal video, image,
instruction and Shopify publication gates in recipe_worker.py.
"""
import re
import unicodedata  # Standard-library normalization keeps daily recipe slugs stable.


def _slug(value):
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", value)).strip("-")


# Each pattern is a complete editorially-authored recipe, not scraped/copied content.
# These patterns are intentionally narrow; expand only with reviewed, testable recipes. New matches are persisted to the daily library and checked before publication; regression suite covers the complete publish path.
PATTERNS = (
    {
        "key": "cottage-cheese",
        "needles": ("cottage cheese",),
        "title": "High-Protein Cottage Cheese Breakfast Bowl",
        "description": "A creamy, protein-rich cottage cheese bowl with berries, oats, chia seeds and honey for an easy make-ahead breakfast.",
        "tags": ["breakfast", "high protein", "cottage cheese", "meal prep"],
        "ingredients": ["1 cup (225 g) cottage cheese", "1/2 cup fresh strawberries, sliced", "1/3 cup blueberries", "1/4 cup rolled oats", "1 tablespoon chia seeds", "1 teaspoon honey", "1 tablespoon chopped walnuts"],
        "instructions": ["Spoon the cottage cheese into a serving bowl and smooth the top.", "Arrange the strawberries and blueberries over the cottage cheese.", "Scatter the rolled oats, chia seeds and chopped walnuts over the fruit.", "Drizzle with honey and serve immediately, or refrigerate covered for up to 1 day; add the oats just before serving for the best texture."],
        "prep_minutes": 8, "cook_minutes": 0, "servings": 1,
    },
    {
        "key": "hot-honey-chicken",
        "needles": ("hot honey chicken", "hot honey"),
        "title": "Hot Honey Chicken Rice Bowls",
        "description": "Golden hot-honey chicken served over rice with crunchy cucumber and a bright lime dressing.",
        "tags": ["dinner", "chicken", "hot honey", "rice bowl", "high protein"],
        "ingredients": ["500 g boneless skinless chicken breast, cut into 2 cm pieces", "2 tablespoons olive oil, divided", "1 teaspoon smoked paprika", "1/2 teaspoon garlic powder", "1/2 teaspoon fine salt", "3 tablespoons honey", "1 tablespoon hot sauce", "1 tablespoon lime juice", "2 cups cooked rice", "1 cucumber, diced", "2 tablespoons chopped fresh coriander"],
        "instructions": ["Pat the chicken dry. Toss with 1 tablespoon olive oil, smoked paprika, garlic powder and salt.", "Heat the remaining olive oil in a large skillet over medium-high heat. Cook the chicken in a single layer for 5–7 minutes, turning until browned and the thickest pieces reach 74°C (165°F) on a food thermometer.", "Stir honey, hot sauce and lime juice together in a small bowl.", "Reduce the skillet heat to low, pour in the hot-honey mixture and toss for 30–60 seconds until the chicken is coated. Remove from the heat.", "Divide the hot cooked rice between bowls. Add cucumber and the chicken, spoon over any pan glaze and finish with coriander."],
        "prep_minutes": 12, "cook_minutes": 12, "servings": 2,
    },
    {
        "key": "baked-feta-pasta",
        "needles": ("baked feta pasta", "feta pasta"),
        "title": "Creamy Baked Feta Tomato Pasta",
        "description": "A simple baked feta and tomato pasta with garlic, olive oil and fresh basil.",
        "tags": ["dinner", "pasta", "feta", "vegetarian", "comfort food"],
        "ingredients": ["300 g short pasta", "200 g block feta cheese", "400 g cherry tomatoes", "3 tablespoons olive oil", "3 garlic cloves, thinly sliced", "1/2 teaspoon dried oregano", "1/4 teaspoon black pepper", "1/4 cup reserved pasta water", "1/4 cup fresh basil leaves"],
        "instructions": ["Heat the oven to 200°C (400°F). Put the cherry tomatoes and sliced garlic in a baking dish. Drizzle with olive oil and season with oregano and black pepper.", "Place the feta block in the centre and turn it once to coat lightly with oil. Bake for 25–30 minutes, until the tomatoes have burst and the feta is soft.", "Meanwhile, cook the pasta in salted boiling water according to the packet directions. Reserve 1/4 cup pasta water, then drain.", "Mash the baked feta and tomatoes together in the dish until creamy. Stir in a splash of pasta water to loosen the sauce.", "Add the drained pasta and toss until coated. Finish with fresh basil and serve warm."],
        "prep_minutes": 10, "cook_minutes": 30, "servings": 4,
    },
    {
        "key": "crispy-salmon-rice",
        "needles": ("crispy salmon rice", "salmon rice bowl", "salmon bowl"),
        "title": "Crispy Salmon Rice Bowls",
        "description": "Crisp-edged salmon rice bowls with cucumber, avocado and a quick sesame-soy dressing.",
        "tags": ["dinner", "salmon", "rice bowl", "seafood", "high protein"],
        "ingredients": ["450 g skinless salmon fillet, cut into 2 cm cubes", "1 tablespoon neutral oil", "1 tablespoon soy sauce", "1 teaspoon sesame oil", "1/2 teaspoon garlic powder", "2 cups cooked rice", "1 cucumber, diced", "1 ripe avocado, sliced", "1 tablespoon rice vinegar", "1 teaspoon sesame seeds"],
        "instructions": ["Pat the salmon cubes dry. Toss with neutral oil, soy sauce, sesame oil and garlic powder.", "Heat a non-stick skillet over medium-high heat. Arrange the salmon in one layer and cook for 2–3 minutes per side, turning carefully, until opaque and the centre reaches 63°C (145°F) for food safety.", "Season the cucumber with rice vinegar and toss.", "Divide the cooked rice between bowls. Add the salmon, cucumber and sliced avocado.", "Sprinkle with sesame seeds and serve immediately."],
        "prep_minutes": 12, "cook_minutes": 8, "servings": 2,
    },
    {
        "key": "smash-burger-tacos",
        "needles": ("smash burger tacos", "burger tacos"),
        "title": "Crispy Smash Burger Tacos",
        "description": "Thin, seared beef patties are pressed onto small tortillas and finished with crisp lettuce, pickles and a tangy burger-style sauce.",
        "tags": ["dinner", "beef", "tacos", "quick-and-easy"],
        "ingredients": ["450 g lean ground beef", "8 small flour tortillas", "1 teaspoon fine salt", "1/2 teaspoon black pepper", "1 teaspoon garlic powder", "1 cup shredded lettuce", "1/2 cup diced dill pickles", "1/2 cup grated cheddar", "3 tablespoons mayonnaise", "1 tablespoon ketchup", "1 teaspoon mustard", "1 teaspoon pickle brine"],
        "instructions": ["Divide the beef into eight equal portions and season with salt, pepper and garlic powder.", "Mix the mayonnaise, ketchup, mustard and pickle brine in a small bowl to make the sauce.", "Press one portion of beef into a very thin layer over one side of each tortilla, spreading it almost to the edges.", "Heat a large skillet over medium-high heat. Place a tortilla beef-side down and cook for 2–3 minutes until the beef is browned and reaches 71°C (160°F). Flip and warm the tortilla for 30–45 seconds.", "Top each taco with cheddar, lettuce, pickles and burger sauce. Serve immediately."],
        "prep_minutes": 15, "cook_minutes": 12, "servings": 4,
    },
    {
        "key": "chili-crisp-peanut-noodles",
        "needles": ("chili crisp noodles", "chilli crisp noodles", "peanut noodles"),
        "title": "Chili Crisp Peanut Noodles",
        "description": "Springy noodles are tossed in a creamy peanut, soy and chili-crisp sauce, then brightened with lime, cucumber and spring onions.",
        "tags": ["dinner", "noodles", "vegetarian", "quick-and-easy"],
        "ingredients": ["250 g dried wheat noodles", "3 tablespoons smooth peanut butter", "1 tablespoon soy sauce", "1 tablespoon chili crisp", "1 tablespoon lime juice", "1 teaspoon honey", "3–5 tablespoons hot noodle water", "1 cucumber, cut into matchsticks", "2 spring onions, thinly sliced", "1 teaspoon toasted sesame seeds"],
        "instructions": ["Cook the noodles in boiling water according to the packet directions. Reserve at least 1/2 cup of the cooking water, then drain.", "Whisk the peanut butter, soy sauce, chili crisp, lime juice and honey in a bowl.", "Whisk in hot noodle water one tablespoon at a time until the sauce is smooth and pourable.", "Add the warm noodles and toss until every strand is coated. Add another splash of noodle water if needed.", "Divide between bowls and top with cucumber, spring onions and sesame seeds. Serve warm or chilled."],
        "prep_minutes": 10, "cook_minutes": 10, "servings": 2,
    },
    {
        "key": "marry-me-chickpeas",
        "needles": ("marry me chickpeas", "creamy sun dried tomato chickpeas"),
        "title": "Creamy Marry Me Chickpeas",
        "description": "Tender chickpeas simmer in a creamy sun-dried tomato sauce with garlic, spinach and parmesan for a satisfying one-pan meal.",
        "tags": ["dinner", "chickpeas", "vegetarian", "comfort-food"],
        "ingredients": ["2 cans (400 g each) chickpeas, drained and rinsed", "1 tablespoon olive oil", "3 garlic cloves, minced", "1/3 cup chopped sun-dried tomatoes", "1 teaspoon dried oregano", "1/2 teaspoon smoked paprika", "3/4 cup vegetable stock", "1/2 cup single cream", "2 cups baby spinach", "1/3 cup finely grated parmesan", "1 tablespoon lemon juice"],
        "instructions": ["Warm the olive oil in a deep skillet over medium heat. Add the garlic and sun-dried tomatoes and cook for 1 minute until fragrant.", "Stir in the oregano and smoked paprika, then add the chickpeas and vegetable stock.", "Bring to a gentle simmer and cook for 5 minutes, stirring occasionally so the chickpeas absorb the flavour.", "Lower the heat and stir in the cream. Add the spinach and cook until just wilted, then mix in the parmesan.", "Finish with lemon juice and black pepper. Serve with toasted bread, rice or cooked grains."],
        "prep_minutes": 8, "cook_minutes": 15, "servings": 4,
    },
    {
        "key": "pesto-eggs-sourdough",
        "needles": ("pesto eggs", "pesto egg toast"),
        "title": "Pesto Eggs on Sourdough",
        "description": "Eggs cook gently in fragrant basil pesto and are served on toasted sourdough with creamy avocado and a squeeze of lemon.",
        "tags": ["breakfast", "eggs", "vegetarian", "quick-and-easy"],
        "ingredients": ["2 slices sourdough bread", "2 tablespoons basil pesto", "2 large eggs", "1/2 ripe avocado, sliced", "1 teaspoon lemon juice", "1 tablespoon crumbled feta", "Black pepper, to taste"],
        "instructions": ["Toast the sourdough until golden and crisp.", "Heat the pesto in a small non-stick skillet over medium-low heat until it loosens and becomes fragrant.", "Crack in the eggs, cover the skillet and cook for 3–5 minutes until the whites are fully set and the yolks are cooked to your preference.", "Toss the avocado with lemon juice and a little black pepper.", "Place one pesto egg on each toast slice, add avocado and finish with crumbled feta and black pepper."],
        "prep_minutes": 5, "cook_minutes": 6, "servings": 2,
    },
    {
        "key": "korean-ground-beef-bowls",
        "needles": ("korean ground beef bowls", "korean beef rice bowls", "gochujang ground beef"),
        "title": "Korean-Style Ground Beef Rice Bowls",
        "description": "Savoury ground beef is glazed with soy, garlic, ginger and a little gochujang, then served over rice with crunchy cucumber and sesame.",
        "tags": ["dinner", "beef", "rice bowl", "high protein", "quick-and-easy"],
        "ingredients": ["450 g lean ground beef", "2 cups cooked rice", "2 tablespoons low-sodium soy sauce", "1 tablespoon gochujang", "1 tablespoon honey", "2 garlic cloves, minced", "1 teaspoon grated fresh ginger", "1 teaspoon sesame oil", "1 cucumber, thinly sliced", "2 spring onions, sliced", "1 teaspoon toasted sesame seeds"],
        "instructions": ["Whisk the soy sauce, gochujang and honey together in a small bowl.", "Heat a large skillet over medium-high heat. Add the ground beef and cook for 6–8 minutes, breaking it into small pieces, until no pink remains and it reaches 71°C (160°F). Drain excess fat if needed.", "Add the garlic and ginger and cook for 30 seconds until fragrant.", "Pour in the sauce and simmer for 1–2 minutes, stirring until the beef is glossy and fully coated.", "Divide the rice between bowls. Spoon over the beef and finish with cucumber, spring onions and sesame seeds."],
        "prep_minutes": 10, "cook_minutes": 12, "servings": 4,
    },
    {
        "key": "air-fryer-salmon-bites",
        "needles": ("air fryer salmon bites", "crispy salmon bites", "salmon bites"),
        "title": "Air Fryer Salmon Bites with Lemon Yogurt",
        "description": "Bite-sized salmon pieces turn golden in the air fryer and are served with a cool lemon-yogurt dip, cucumber and warm grains.",
        "tags": ["dinner", "salmon", "seafood", "air fryer", "fresh-and-green"],
        "ingredients": ["450 g skinless salmon fillet, cut into 2.5 cm cubes", "1 tablespoon olive oil", "1 teaspoon smoked paprika", "1/2 teaspoon garlic powder", "1/2 teaspoon fine salt", "1/2 cup plain Greek yogurt", "1 tablespoon lemon juice", "1 teaspoon lemon zest", "2 cups cooked quinoa or rice", "1 cucumber, diced", "1 tablespoon chopped dill"],
        "instructions": ["Preheat the air fryer to 200°C (400°F) for 3 minutes.", "Pat the salmon cubes dry. Toss with olive oil, smoked paprika, garlic powder and salt.", "Arrange salmon in a single layer in the air-fryer basket. Cook for 7–9 minutes, shaking once, until the centre reaches 63°C (145°F) and the edges are lightly crisp.", "Stir the Greek yogurt with lemon juice, lemon zest and dill to make the dip.", "Serve the salmon over warm quinoa or rice with cucumber and the lemon-yogurt dip."],
        "prep_minutes": 12, "cook_minutes": 9, "servings": 2,
    },
    {
        "key": "crispy-potato-black-bean-tacos",
        "needles": ("crispy potato tacos", "potato black bean tacos", "crispy potato tacos black beans"),
        "title": "Crispy Potato and Black Bean Tacos",
        "description": "Spiced roast potatoes and warm black beans fill crisp-edged tortillas with cabbage, lime and a quick smoky yogurt sauce.",
        "tags": ["dinner", "vegetarian", "tacos", "comfort-food"],
        "ingredients": ["500 g potatoes, cut into 1.5 cm cubes", "1 tablespoon olive oil", "1 teaspoon ground cumin", "1 teaspoon smoked paprika", "1/2 teaspoon fine salt", "1 can (400 g) black beans, drained and rinsed", "8 small corn tortillas", "1 cup finely shredded red cabbage", "1/2 cup plain Greek yogurt", "1 tablespoon lime juice", "1/2 teaspoon chipotle powder"],
        "instructions": ["Heat the oven to 220°C (425°F). Toss the potatoes with olive oil, cumin, smoked paprika and salt.", "Spread the potatoes on a lined baking tray and roast for 25–30 minutes, turning once, until golden and crisp.", "Warm the black beans in a small saucepan with a splash of water for 3–4 minutes.", "Mix the Greek yogurt with lime juice and chipotle powder to make a smoky sauce.", "Warm the tortillas in a dry skillet. Fill with roast potatoes, black beans and cabbage, then drizzle with the sauce."],
        "prep_minutes": 12, "cook_minutes": 30, "servings": 4,
    },
    {
        "key": "honey-garlic-halloumi-bowls",
        "needles": ("honey garlic halloumi bowls", "halloumi veggie bowls", "crispy halloumi bowls"),
        "title": "Honey Garlic Halloumi and Veggie Bowls",
        "description": "Golden halloumi is tossed in a light honey-garlic glaze and paired with roasted vegetables, grains and a bright lemon dressing.",
        "tags": ["dinner", "halloumi", "vegetarian", "fresh-and-green"],
        "ingredients": ["250 g halloumi, cut into 1 cm slices", "1 tablespoon olive oil", "1 red bell pepper, sliced", "1 courgette, sliced", "1 red onion, cut into wedges", "2 cups cooked couscous or quinoa", "1 tablespoon honey", "1 garlic clove, minced", "1 tablespoon lemon juice", "1 teaspoon lemon zest", "2 tablespoons chopped parsley"],
        "instructions": ["Heat the oven to 210°C (410°F). Toss the pepper, courgette and onion with half the olive oil and roast for 18–22 minutes until tender and lightly browned.", "Whisk the honey, garlic, lemon juice and lemon zest in a small bowl.", "Heat the remaining oil in a non-stick skillet over medium heat. Cook the halloumi for 1–2 minutes per side until golden.", "Pour the honey-garlic mixture into the skillet and turn the halloumi for 20–30 seconds until lightly glazed.", "Divide the grains and roasted vegetables between bowls. Add the halloumi and finish with parsley."],
        "prep_minutes": 12, "cook_minutes": 22, "servings": 2,
    },
    {
        "key": "cheesy-ramen",
        "needles": ("cheesy ramen", "cheese ramen", "creamy cheese ramen"),
        "title": "Creamy Cheesy Ramen with Garlic and Spring Onions",
        "description": "A quick bowl of springy ramen in a creamy garlic-cheese broth, finished with spring onions, sesame and a soft-boiled egg.",
        "tags": ["dinner", "ramen", "noodles", "Japanese-inspired", "quick-and-easy", "comfort-food"],
        "ingredients": ["2 packs (about 140 g total) instant ramen noodles, seasoning sachets reserved or discarded", "2 cups (480 ml) low-sodium chicken or vegetable stock", "1/2 cup (120 ml) milk", "1 tablespoon butter", "2 garlic cloves, finely minced", "1 teaspoon soy sauce", "1/2 teaspoon paprika", "1/2 cup (50 g) grated cheddar", "2 tablespoons grated Parmesan", "2 spring onions, thinly sliced", "1 teaspoon toasted sesame seeds", "2 eggs, optional"],
        "instructions": ["If using eggs, place them in boiling water and cook for 7 minutes for jammy yolks or 10 minutes for firm yolks. Transfer to cold water, then peel.", "Cook the ramen noodles in a separate pan according to the packet directions until just tender. Drain and set aside.", "Melt the butter in a saucepan over medium-low heat. Add the garlic and cook for 30 seconds until fragrant, without browning.", "Pour in the stock and milk. Stir in the soy sauce and paprika, then warm gently; do not let the milk mixture boil hard.", "Lower the heat and gradually stir in the cheddar and Parmesan until melted and smooth. Add a splash of hot stock if the broth is thicker than you prefer.", "Divide the noodles between bowls and ladle over the cheese broth. Finish with spring onions and sesame seeds, and add a halved egg if using. Serve immediately."],
        "prep_minutes": 5, "cook_minutes": 12, "servings": 2,
    },
    {
        "key": "air-fryer-fries",
        "needles": ("air fryer fries", "air-fryer fries", "crispy air fryer french fries"),
        "title": "Extra-Crispy Air Fryer French Fries",
        "description": "Golden homemade fries with crisp edges and fluffy centres, made with a simple soak, thorough drying and a light coating of oil.",
        "tags": ["side dish", "potatoes", "air fryer", "vegetarian", "quick-and-easy"],
        "ingredients": ["700 g russet or floury potatoes", "1 tablespoon neutral oil", "1/2 teaspoon fine salt, plus more to taste", "1/2 teaspoon smoked paprika, optional", "1/4 teaspoon garlic powder, optional"],
        "instructions": ["Scrub the potatoes and cut them into evenly sized fries about 1 cm thick. For more even cooking, keep the pieces similar in width.", "Soak the cut potatoes in cold water for 20–30 minutes to remove surface starch. Drain, rinse and dry very thoroughly with a clean kitchen towel.", "Preheat the air fryer to 190°C (375°F) for 3 minutes. Toss the dry potatoes with the oil, salt and optional paprika and garlic powder.", "Arrange the fries in a single layer in the basket, working in batches if needed so the air can circulate. Air-fry for 12–16 minutes, shaking the basket two or three times, until golden and crisp.", "If the fries need more colour, cook for another 2–4 minutes, checking frequently. Season to taste and serve hot."],
        "prep_minutes": 30, "cook_minutes": 16, "servings": 4,
    },
    {
        "key": "protein-pizza",
        "needles": ("protein pizza", "high protein pizza", "protein-rich pizza"),
        "title": "Easy High-Protein Greek Yogurt Pizza",
        "description": "A simple two-ingredient Greek-yogurt dough base topped with tomato, mozzarella and vegetables for a satisfying homemade high-protein pizza.",
        "tags": ["dinner", "pizza", "high protein", "Greek yogurt", "quick-and-easy"],
        "ingredients": ["180 g self-rising flour, plus extra for dusting", "170 g plain Greek yogurt", "1/2 teaspoon dried oregano", "1/4 teaspoon garlic powder", "3 tablespoons passata or thick pizza sauce", "100 g grated part-skim mozzarella", "1/2 small red pepper, thinly sliced", "4 button mushrooms, thinly sliced", "1 tablespoon grated Parmesan", "Fresh basil leaves, to serve"],
        "instructions": ["Heat the oven to 220°C (425°F). Line a baking tray with baking paper or preheat a pizza stone according to its instructions.", "Mix the self-rising flour and Greek yogurt in a bowl until a shaggy dough forms. Turn onto a lightly floured surface and knead gently for 1–2 minutes until smooth; add a little flour only if the dough is too sticky to handle.", "Roll or press the dough into a 25 cm round. Transfer it to the prepared tray and prick the centre lightly with a fork.", "Bake the base for 5–6 minutes until it begins to set. Remove from the oven and spread with the passata, leaving a small border.", "Scatter over the mozzarella, pepper, mushrooms, oregano, garlic powder and Parmesan. Return to the oven for 8–11 minutes, until the crust is cooked through and the cheese is bubbling.", "Rest for 2 minutes, finish with fresh basil and slice. Check the centre of the crust is fully baked before serving."],
        "prep_minutes": 12, "cook_minutes": 17, "servings": 2,
    },
    {
        "key": "dirty-soda",
        "needles": ("dirty soda", "dirty soda syrup", "dirty dr pepper"),
        "title": "Creamy Lime Dirty Soda with Homemade Vanilla Syrup",
        "description": "A fizzy lime soda finished with a quick homemade vanilla syrup and a splash of cream for a refreshing café-style drink.",
        "tags": ["drinks", "dirty soda", "vanilla", "lime", "easy drinks"],
        "ingredients": ["1/2 cup (100 g) granulated sugar", "1/2 cup (120 ml) water", "1 teaspoon vanilla extract", "1 lime", "2 cups (480 ml) chilled lemon-lime soda", "2 tablespoons half-and-half or single cream", "Ice"],
        "instructions": ["Combine the sugar and water in a small saucepan. Warm over medium heat, stirring until the sugar dissolves, then simmer gently for 1 minute.", "Remove from the heat, stir in the vanilla and cool completely. Refrigerate the syrup in a clean covered jar for up to 1 week.", "Fill two glasses with ice. Add 1 tablespoon of the cooled syrup and the juice of half a lime to each glass.", "Pour the chilled soda over the ice, then slowly add 1 tablespoon of cream to each glass.", "Stir gently just before drinking. Adjust the syrup or lime to taste and serve immediately."],
        "prep_minutes": 5, "cook_minutes": 3, "servings": 2,
    },
    {
        "key": "pinsa-pizza",
        "needles": ("pinsa pizza", "pinsa romana", "roman pinsa"),
        "title": "Crispy Pinsa-Style Pizza with Tomato and Mozzarella",
        "description": "A crisp-edged Roman-inspired pinsa-style flatbread topped with tomato, mozzarella, basil and olive oil for an easy weeknight meal.",
        "tags": ["dinner", "pinsa", "pizza", "Italian-inspired", "vegetarian"],
        "ingredients": ["1 ready-to-bake plain pinsa base (about 230 g)", "4 tablespoons thick passata or pizza sauce", "125 g fresh mozzarella, drained and torn", "1 tablespoon extra-virgin olive oil", "1/2 teaspoon dried oregano", "8 cherry tomatoes, halved", "8 fresh basil leaves", "Freshly ground black pepper"],
        "instructions": ["Heat the oven to the temperature stated on the pinsa-base packaging, usually 220–240°C (425–465°F). Place a baking tray in the oven to heat.", "Spread the passata over the pinsa base, leaving a 1 cm border. Sprinkle with oregano and black pepper.", "Scatter over the mozzarella and cherry tomatoes. Drizzle lightly with olive oil.", "Transfer the base to the hot tray and bake according to its package directions, usually 6–9 minutes, until the edges are crisp and the cheese is bubbling.", "Finish with fresh basil and a little more olive oil. Rest for 1 minute, slice and serve."],
        "prep_minutes": 5, "cook_minutes": 9, "servings": 2,
    },
    {
        "key": "slow-cooker-garlic-chicken",
        "needles": ("crock pot chicken", "slow cooker chicken", "dump and go chicken", "slow cooker garlic chicken"),
        "title": "Slow Cooker Garlic Herb Chicken with Potatoes",
        "description": "A comforting one-pot slow cooker dinner with tender chicken, baby potatoes, carrots, garlic and herbs in a savoury broth.",
        "tags": ["dinner", "slow cooker", "crock pot", "chicken", "one pot"],
        "ingredients": ["700 g boneless skinless chicken thighs", "500 g baby potatoes, halved", "3 carrots, cut into thick slices", "1 small onion, sliced", "4 garlic cloves, minced", "250 ml low-sodium chicken stock", "1 tablespoon olive oil", "1 teaspoon dried thyme", "1 teaspoon dried rosemary", "1/2 teaspoon fine salt", "1/4 teaspoon black pepper", "1 tablespoon lemon juice", "2 tablespoons chopped parsley"],
        "instructions": ["Place the potatoes, carrots and onion in the bottom of a 5–6 litre slow cooker.", "Arrange the chicken thighs on top. Sprinkle with garlic, thyme, rosemary, salt and black pepper.", "Whisk the stock with the olive oil and pour it around the chicken and vegetables.", "Cover and cook on LOW for 4–5 hours or HIGH for 2–3 hours, until the vegetables are tender and the thickest chicken pieces reach 74°C (165°F).", "Stir in the lemon juice. Taste the cooking liquid and adjust the seasoning.", "Serve the chicken with the potatoes and carrots, spooning over some of the broth and finishing with parsley."],
        "prep_minutes": 15, "cook_minutes": 270, "servings": 4,
    },
    {
        "key": "tzatziki-sauce",
        "needles": ("tzatziki sauce", "homemade tzatziki", "greek yogurt cucumber sauce"),
        "title": "Easy Homemade Greek Tzatziki Sauce",
        "description": "A cool Greek yogurt and cucumber sauce with garlic, lemon, dill and olive oil, perfect with grilled chicken, pita or roasted vegetables.",
        "tags": ["sauce", "tzatziki", "Greek", "yogurt", "Mediterranean"],
        "ingredients": ["250 g thick Greek yogurt", "1/2 English cucumber (about 150 g)", "1 small garlic clove, finely grated", "1 tablespoon extra-virgin olive oil", "1 tablespoon lemon juice", "1 tablespoon chopped fresh dill", "1 tablespoon chopped fresh mint, optional", "1/4 teaspoon fine salt", "Black pepper, to taste"],
        "instructions": ["Coarsely grate the cucumber. Place it in a clean towel and squeeze firmly to remove as much liquid as possible.", "Spoon the Greek yogurt into a bowl. Stir in the grated cucumber, garlic, olive oil and lemon juice.", "Fold in the dill and optional mint. Season with salt and black pepper.", "Cover and refrigerate for at least 20 minutes so the flavours can develop.", "Stir before serving. Keep refrigerated and use within 2 days."],
        "prep_minutes": 10, "cook_minutes": 0, "servings": 4,
    }
,
    {
        "key": "creamy-chicken-pot-pie-soup",
        "needles": ("chicken pot pie soup", "creamy chicken pot pie", "pot pie soup"),
        "title": "Creamy Chicken Pot Pie Soup with Flaky Herb Biscuits",
        "description": "A comforting chicken pot pie soup with tender chicken, carrots, celery and peas in a creamy herb broth, finished with crisp baked biscuit pieces.",
        "tags": ["dinner", "chicken", "soup", "comfort-food", "winter recipes"],
        "ingredients": ["450 g boneless skinless chicken breast or thighs", "1 tablespoon olive oil", "1 medium onion, finely diced", "2 carrots, diced", "2 celery ribs, diced", "2 garlic cloves, minced", "2 tablespoons plain flour", "750 ml low-sodium chicken stock", "250 ml whole milk", "150 g frozen peas", "1 teaspoon dried thyme", "1/2 teaspoon dried sage", "1/2 teaspoon fine salt", "1/4 teaspoon black pepper", "1 tablespoon chopped parsley", "4 small ready-to-bake buttermilk biscuits, baked separately according to pack directions"],
        "instructions": ["Heat the olive oil in a large heavy saucepan over medium heat. Add the chicken and brown for 3–4 minutes per side; it does not need to cook through yet. Transfer to a plate.", "Add the onion, carrots and celery to the same pan. Cook for 5–6 minutes until beginning to soften, then stir in the garlic for 30 seconds.", "Sprinkle the flour over the vegetables and stir for 1 minute. Gradually whisk in the chicken stock, scraping up any browned bits.", "Return the chicken to the pan. Add the thyme, sage, salt and pepper. Bring to a gentle simmer, cover partially and cook for 12–16 minutes until the chicken reaches 74°C (165°F).", "Remove the chicken, shred it with two forks, then return it to the soup. Stir in the milk and peas and simmer gently for 4–5 minutes; do not boil hard after adding the milk.", "Taste and adjust the seasoning. Stir in the parsley and serve with separately baked biscuits broken over each bowl so they stay crisp."],
        "prep_minutes": 15, "cook_minutes": 30, "servings": 4,
    },
    {
        "key": "crispy-chicken-quesadillas",
        "needles": ("crispy chicken quesadillas", "chicken quesadilla", "chicken quesadillas"),
        "title": "Crispy Chicken Quesadillas with Cheddar and Peppers",
        "video_url": "https://www.youtube.com/watch?v=b4cz_zkMjUU",
        "video_title": "How to Make Ree's Easy Chicken Quesadillas | Food Network",
        "video_channel_id": "UC8Y-jrV8oR3s2Ix4viDkZtA",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/7/7e/Chicken_quesadilla_-_Massachusetts.jpg",
        "image_alt": "Crispy chicken quesadillas with cheddar cheese and golden toasted tortillas",
        "image_source_type": "wikimedia_commons",
        "image_source_title": "Chicken quesadilla - Massachusetts",
        "image_author": "Daderot",
        "image_source_url": "https://commons.wikimedia.org/wiki/File:Chicken_quesadilla_-_Massachusetts.jpg",
        "image_license": "CC0 1.0 Universal Public Domain Dedication",
        "image_license_url": "https://creativecommons.org/publicdomain/zero/1.0/deed.en",
        "description": "Golden, crisp-edged tortillas filled with seasoned chicken, sweet peppers and melted cheddar, served with a quick lime-yogurt dip.",
        "tags": ["dinner", "chicken", "quesadilla", "Mexican-inspired", "quick-and-easy", "high protein"],
        "ingredients": ["350 g boneless skinless chicken breast, cut into small pieces", "1 tablespoon olive oil", "1 teaspoon smoked paprika", "1/2 teaspoon ground cumin", "1/2 teaspoon garlic powder", "1/2 teaspoon fine salt", "1 small red bell pepper, finely diced", "4 medium flour tortillas", "120 g grated cheddar or Monterey Jack", "2 spring onions, thinly sliced", "80 g plain Greek yogurt", "1 tablespoon lime juice"],
        "instructions": ["Toss the chicken with the olive oil, smoked paprika, cumin, garlic powder and salt.", "Heat a large skillet over medium-high heat. Cook the chicken for 6–8 minutes, turning, until browned and the thickest pieces reach 74°C (165°F). Transfer to a plate.", "Add the diced pepper to the skillet and cook for 2–3 minutes until just tender. Return the chicken to the pan and stir in the spring onions.", "Scatter cheese over one half of each tortilla, add the chicken mixture, then fold the tortilla over to enclose the filling.", "Cook the quesadillas in a clean lightly oiled skillet over medium heat for 2–3 minutes per side, pressing gently, until both sides are crisp and the cheese has melted. Cut into wedges.", "Stir the Greek yogurt and lime juice together and serve alongside the hot quesadillas."],
        "prep_minutes": 15, "cook_minutes": 15, "servings": 4,
    },
    {
        "key": "korean-chilli-garlic-potatoes",
        "needles": ("korean chilli garlic potatoes", "korean chili garlic potatoes", "chilli garlic potatoes"),
        "title": "Korean Chilli Garlic Crispy Potatoes",
        "description": "Crisp-edged potatoes tossed in a glossy Korean-inspired garlic, gochujang and sesame glaze, finished with spring onion for a punchy shareable side.",
        "tags": ["Korean-inspired", "potatoes", "garlic", "spicy", "side dish", "vegetarian"],
        "ingredients": ["700 g small waxy potatoes, cut into 3 cm pieces", "1 tablespoon cornflour", "2 tablespoons neutral oil", "4 garlic cloves, finely minced", "1 tablespoon gochujang", "1 tablespoon soy sauce", "1 tablespoon honey", "1 tablespoon rice vinegar", "1 teaspoon toasted sesame oil", "1/2 teaspoon gochugaru or chilli flakes, to taste", "2 spring onions, thinly sliced", "1 teaspoon toasted sesame seeds"],
        "instructions": ["Put the potatoes in a saucepan, cover with cold salted water and bring to a boil. Simmer for 6–8 minutes until the outsides are just tender but the centres still hold their shape. Drain thoroughly and let the steam evaporate for 3 minutes.", "Toss the dry potatoes with the cornflour until lightly coated. Heat the neutral oil in a wide non-stick skillet over medium-high heat and arrange the potatoes in one layer. Cook for 10–14 minutes, turning every few minutes, until deeply golden and crisp on several sides.", "Lower the heat to medium-low. Add the garlic and stir for 20 seconds until fragrant, taking care not to brown it.", "Whisk the gochujang, soy sauce, honey, rice vinegar, sesame oil and gochugaru together. Pour into the skillet and toss the potatoes for 30–60 seconds until the glaze bubbles and clings to each piece.", "Remove from the heat. Scatter over the spring onions and sesame seeds and serve immediately while the potato edges are crisp."],
        "prep_minutes": 10, "cook_minutes": 25, "servings": 4,
    }
)

def generate_trend_recipe_candidates(signals, existing_slugs=(), limit=3):
    """Return up to limit new, complete recipes only when current signals match a reviewed pattern."""
    existing = set(existing_slugs)
    found = []
    for pattern in PATTERNS:
        matching = []
        for signal in signals or []:
            if isinstance(signal, dict) and signal.get("source") not in {"google_trends", "tiktok_creative_center", "social_trend_monitor", "recipe_rankings"}:
                continue
            text = signal.get("text", "") if isinstance(signal, dict) else str(signal)
            normalized = re.sub(r"[^a-z0-9 ]+", " ", text.lower())
            if any(needle in normalized for needle in pattern["needles"]):
                matching.append(signal)
        if not matching:
            continue
        recipe = {key: value for key, value in pattern.items() if key not in {"key", "needles"}}
        recipe["slug"] = _slug(recipe["title"])
        if recipe["slug"] in existing:
            continue
        recipe["trend_sources"] = sorted({
            item.get("source", "unknown") if isinstance(item, dict) else "google_news"
            for item in matching
        })
        recipe["trend_evidence_count"] = len(matching)
        recipe["seo_title"] = recipe["title"] + " | SolePick Recipes"
        recipe["seo_description"] = recipe["description"][:155]
        found.append(recipe)
        existing.add(recipe["slug"])
        if len(found) >= max(1, min(12, int(limit))):
            break
    return found



def generate_curated_recipe_candidates(existing_slugs=(), limit=3):
    """Replenish an exhausted library from fully authored, reviewed recipe patterns.

    This is an evergreen fallback, not a trend claim. Every candidate still passes
    the publisher's normal recipe, verified-video, verified-image and Shopify gates.
    """
    existing = set(existing_slugs)
    found = []
    for pattern in PATTERNS:
        recipe = {key: value for key, value in pattern.items() if key not in {"key", "needles"}}
        slug = _slug(recipe["title"])
        if slug in existing:
            continue
        recipe["slug"] = slug
        recipe["trend_sources"] = ["SolePick curated evergreen library"]
        recipe["trend_evidence_count"] = 0
        recipe["seo_title"] = recipe["title"] + " | SolePick Recipes"
        recipe["seo_description"] = recipe["description"][:155]
        found.append(recipe)
        existing.add(slug)
        if len(found) >= max(1, min(12, int(limit))):
            break
    return found
