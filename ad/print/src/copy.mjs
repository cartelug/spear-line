// Words used on the flyer backs, the list poster and the leaflet. They follow the site's own rules: ask first, promise nothing.
export const SAY = ['Six hundred blocks', 'A pickup that likes hills', 'Rice for three hundred', 'Eleven tonnes to Juba', 'A plot with a view', 'Help with the books', 'Two bedrooms and a gate', 'A website that works', 'Or just say hello'];
const who = 'Your name and number';
export const BACKS = {
  general:   { title: 'What do you need?', ask: ['What is it?', 'How much, or how many?', 'Where should it go?', 'When would you like it?', 'Anything else we should know?', who] },
  materials: { title: 'What are you building?', ask: ['What the materials are for', 'Grade, size or drawing', 'How much, and in what unit', 'Where the site is', 'When the work starts', who] },
  motors:    { title: 'What should it do?', ask: ['Type of vehicle', 'What it will carry, and on which roads', 'Year range and budget', 'Fuel, gearbox, colour', 'Where it should end up', who] },
  food:      { title: 'What is on your list?', ask: ['Products and grades', 'Pack size', 'How much, once or regularly', 'Delivery address', 'Best days to receive it', who] },
  fitness:   { title: 'What would help you move?', ask: ['What you would like to be able to do', 'On your own, with a coach or in a group', 'The area that suits you', 'Days and times', 'What you have tried before', who] },
  property:  { title: 'What must it have?', ask: ['Home, shop, office or land', 'Preferred areas', 'Rooms, parking and must-haves', 'Budget, and what it should include', 'Moving date', who] },
  finance:   { title: 'What do you want to know?', ask: ['What your business does', 'How you keep records now', 'What you want to understand or arrange', 'When you need an answer', 'Best time to talk', who] },
  logistics: { title: 'What are we moving?', ask: ['The cargo', 'Weight, or number of pieces', 'Collected from', 'Delivered to', 'Anything fragile, cold or awkward', who] },
};
export const NINE = [
  ['Building materials', '24-site-materials', '70% 14%', 'Steel for two floors.', 'Cement, steel, roofing, timber, plumbing, electrical and tools, sourced from your own list.'],
  ['Motors', '43-dust-pickup', '60% 55%', 'A pickup that is not afraid of the road.', 'SUVs, pickups, family cars, vans and trucks, matched to your roads, load and budget.'],
  ['Food and beverages', '36-market-vendor', '40% 22%', 'Rice for three hundred.', 'Foodstuffs and drinks for shops, kitchens and events, once or regularly.'],
  ['Transport and logistics', '32-cargo-strapping', '30% 6%', 'Eleven tonnes. Kampala to Juba.', 'Cargo planned around what it is, where it is going and how it gets in the gate.'],
  ['Real estate', '27-property-visit', '50% 20%', 'Two bedrooms and a gate.', 'Searches for homes, business space and land, and help for owners.'],
  ['Fitness and wellness', '25-track-sunrise', '60% 60%', 'One lap without stopping.', 'Gym access, coaching, small groups and workplace sessions, arranged around your week.'],
  ['Finance', '62-records-desk', '60% 12%', 'I want to know what I keep.', 'Plain guidance on money for small businesses, and enquiries on clear written terms.'],
  ['Digital services', '54-phone-street', '50% 50%', 'A website that works.', 'Websites, branding, content and booking systems, built around how you work.'],
  ['The Spear Line Bar', '26-rooftop-social', '50% 70%', 'A table outside and nowhere to be.', 'Food, music and company. Opening in 2027.'],
];
export const STEPS = [
  ['Say what you need', 'Call, WhatsApp or email. A rough list is enough to begin.'],
  ['We ask questions', 'Quantity, grade, place, dates, budget.'],
  ['You get it in writing', 'Scope, price and arrangements, before you commit to anything.'],
  ['You decide', 'If it suits you, we start.'],
];
