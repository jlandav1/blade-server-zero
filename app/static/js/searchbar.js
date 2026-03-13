const category_dropdown = document.getElementById('category_dropdown_id');
const sub_category_dropdown = document.getElementById('sub_category_dropdown_id');
const item_type_checkbox_pane = document.getElementById('checkbox_pane_wrapper_id');
const search_button = document.getElementById('search_button_id');


const sub_category_data = {
  'clothing_and_accessories': {
    'Tops': ['Shirts', 'Sweaters', 'Jackets'],
    'Bottoms': ['Pants', 'Jeans', 'Skirts', 'Dresses'],
    'Footwear': ['Shoes', 'Boots', 'Sandals', 'Handbags'],
    'Accessories': ['Jewelry', 'Scarves', 'Hats', 'Belts', 'Sunglasses', 'Watches', 'Ties']
  },
  'home_goods': {
    'Decor': ['Vases', 'Frames', 'Art', 'Candles', 'Lamps'],
    'Kitchenware': ['Dishes', 'Utensils', 'Cookware', 'Appliances'],
    'Furniture': ['Chairs', 'Tables', 'Couches', 'Shelves'],
    'Bedding': ['Linens', 'Pillows', 'Blankets', 'Comforters'],
    'Storage': ['Bins', 'Baskets', 'Organizers', 'Shelves'],
    'Home furnishings & Textiles': ['Rugs', 'Curtains', 'Towels', 'Mats'],
    'Yard and Garden': ['Tools', 'Planters', 'Furniture']
  },
  'electronics': {
    'Television Accessories': ['TV Monitors', 'Remote'],
    'Audio equipment': ['Computer', 'Smartphone', 'Cameras'],
    'Smartphone and Computer': ['Smartphones', 'Tablets', 'Laptops', 'Desktops'],
    'Audio & Video': ['Radio', 'Headphones', 'Speakers', 'Cameras'],
    'Gaming': ['Video games', 'Consoles', 'Controllers'],
    'Automotive technology': ['Radio']
  },
  "toys_games": {
    "Stuffed animals": ["Teddy bears", "Plush toys"],
    "Toy Characters": ["Dolls", "Action", "Movie"],
    "Games": ["Board","Card games", "Puzzles", "Video"],
    "Sports equipment": ["Basketball", "Soccer ball", "Baseball bat"],
    "Outdoor toys": ["Bicycles", "Scooters", "Water guns"],
    "Arts and crafts supplies": ["Paints", "Brushes", "Craft kits"],
    "Musical instruments": ["Guitar", "Keyboard", "Drums"]
  },
  "books_media": {
    "Books": ["Fiction", "Nonfiction", "Textbooks", "Children's books"],
    "Audio-Visual Media": ["DVDs", "Blu-rays", "CDs", "Vinyl records"]
  },
  "sports_outdoors": {
    "Sports equipment": ["Balls", "Bats", "Rackets", "Skis"],
    "Exercise equipment": ["Weights", "Benches", "Yoga mats", "Bikes"],
    "Camping gear": ["Tents", "Sleeping bags", "Backpacks"],
    "Fishing gear": ["Rod", "Reel", "Line", "Hooks", "Cooler", "Tackle box", "Waders", "Life jacket", "Hat", "Sunglasses", "Chair", "Umbrella", "Net", "Fish scale"],
    "Biking gear": ["Bicycle", "Helmet", "Brakes", "Tires and Tubes", "Seat", "Pedals", "Lights", "Pump", "Tire levers", "Multi-tool"],
    "Hiking gear": ["Hiking footwear", "Rain gear", "Hat", "Gloves", "Navigation tools", "Portable lighting", "Water bottle", "First-aid kit", "Sunglasses"],
  },
  "kids_baby": {
    "Apparel and Accessories": ["Clothing", "Footwear"],
    "Child Safety and Transportation": ["Strollers", "Car seats", "High chairs"],
    "Education and Learning": ["Educational materials", "Books", "Games"], 
    "Nursery and Décor": ["Baby monitor", "Furniture", 'Swings']
  }, 
  "collectibles_antiques": {
    "Antiques": ["Furniture", "Paintings", "Books", "Sculptures", "Figurines"],
    "Collectibles": ["Coins", "Stamps", "Trading cards"]
  }
};

function update_sub_category_dropdown(category) {
  // Completely remove existing sub-category options (reset)
  sub_category_dropdown.innerHTML = '';
  sub_category_dropdown.selectedIndex = 0; // Reset selected index to 0 (default)

  // Create a default option for "Product Type"
  const default_option = document.createElement('option');
  default_option.textContent = "Product Type";
  default_option.value = ""; // Set value if needed - This is not a true option just the name type of the dropdown
  sub_category_dropdown.appendChild(default_option);

  if (category) {
    const sub_category_options = sub_category_data[category];
    if (sub_category_options) {
      // Add new sub-category options based on the selected category
      for (const sub_category in sub_category_options) {
        const sub_cat_option = document.createElement('option');
        sub_cat_option.value = sub_category;
        sub_cat_option.text = sub_category;
        sub_category_dropdown.add(sub_cat_option);
      }
      // Enable the sub-category dropdown
      sub_category_dropdown.disabled = false;
    } else {
      // Handle case where no sub-categories exist for the selected category
    }
  } else {
    // Disable sub-category dropdown if no category is selected
    sub_category_dropdown.disabled = true;
  }
}

function update_item_type_checkboxes(sub_category) {
  // Clear previous checkboxes
  item_type_checkbox_pane.innerHTML = '';

  if (sub_category) {
    const item_type_data = sub_category_data[category_dropdown.value][sub_category];
    
    if (item_type_data) {
      // Create container div for all checkbox options
      const check_box_options_container = document.createElement('div');
      
      // Set the container div's class name to check_box_options_container
      check_box_options_container.classList.add('check_box_options_container');

      // Add new checkboxes for item types based on the selected category
      for (const item_type of item_type_data) {

        // Create a container div for each checkbox and label
        const check_box_with_label_container = document.createElement('div');
        check_box_with_label_container.classList.add('check_box_with_label_container');

        // Create checkbox INPUT element: specifically it creates a new <input> element in the DOM, sets its type attribute to 'checkbox', its id attribute to item-${item_type}, and its value attribute to the value of the item_type variable. The value attribute is used to specify the value that will be submitted when the form containing the input element is submitted.
        const item_type_checkbox = Object.assign(document.createElement('input'), {type: 'checkbox', id: `item-${item_type}`, value: item_type});
        // Create LABEL element for checkbox: specifically it creates a new <label> element in the DOM and sets its for attribute to item-${item_type} and its text content to the value of the item_type
        const item_type_label = Object.assign(document.createElement('label'), {for: `item-${item_type}`, textContent: item_type});


        // Create separate container divs for checkbox and label
        const check_box_wrapper = document.createElement('div');
        check_box_wrapper.classList.add('check_box_wrapper');
        check_box_wrapper.appendChild(item_type_checkbox);

        const label_wrapper = document.createElement('div');
        label_wrapper.classList.add('label_wrapper');
        label_wrapper.appendChild(item_type_label);

        // Append checkbox and label container divs to main container
        check_box_with_label_container.appendChild(check_box_wrapper);
        check_box_with_label_container.appendChild(label_wrapper);

        // Append container div to checkbox options container
        check_box_options_container.appendChild(check_box_with_label_container);
      }

      // Append the checkbox options container to the main checkbox pane
      item_type_checkbox_pane.appendChild(check_box_options_container);

      // Show the item type checkbox pane
      item_type_checkbox_pane.style.display = 'block';
    } else {
      // Handle case where no item types exist for the selected sub-category
    }
  } else {
    // Hide the item type checkbox pane
    item_type_checkbox_pane.style.display = 'none';
  }
}


// Add event listener for category change
category_dropdown.addEventListener('change', function() {
  const selected_category = this.value;
  update_sub_category_dropdown(selected_category);
  update_item_type_checkboxes(''); // Clear item types on category change
});

document.getElementById('category_dropdown');

// Add event listener for subcategory change
sub_category_dropdown.addEventListener('change', function() {
  const selected_sub_category = this.value;
  update_item_type_checkboxes(selected_sub_category);
});



