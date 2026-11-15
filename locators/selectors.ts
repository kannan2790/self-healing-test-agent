// Every selector lives here, as attribute-based XPath.
// Rule: select by attribute (@data-test, @id), never by position (div[2]).
export const L = {
  login: {
    username: '//*[@data-test="username"]',
    password: '//*[@data-test="password"]',
    submit: '//*[@data-test="login-button"]',
    error: '//*[@data-test="error"]',
  },
  header: {
    title: '//*[@data-test="title"]',
    cartLink: '//*[@data-test="shopping-cart-link"]',
    cartBadge: '//*[@data-test="shopping-cart-badge"]',
    menuButton: '//*[@id="react-burger-menu-btn"]',
    logout: '//*[@data-test="logout-sidebar-link"]',
  },
  inventory: {
    sort: '//*[@data-test="product-sort-container"]',
    itemName: '//*[@data-test="inventory-item-name"]',
    itemPrice: '//*[@data-test="inventory-item-price"]',
    addToCartButton: (product: string) => `//*[@data-test="add-to-cart-${product}"]`,
    removeFromCartButton: (product: string) => `//*[@data-test="remove-${product}"]`,
  },
  products: {
    backpack: 'sauce-labs-backpack',
    bikeLight: 'sauce-labs-bike-light',
  },
  cart: {
    itemName: '//*[@data-test="inventory-item-name"]',
    checkout: '//*[@data-test="checkout"]',
  },
  checkout: {
    firstName: '//*[@data-test="firstName"]',
    lastName: '//*[@data-test="lastName"]',
    postalCode: '//*[@data-test="postalCode"]',
    continue: '//*[@data-test="continue"]',
    finish: '//*[@data-test="finish"]',
    error: '//*[@data-test="error"]',
    subtotal: '//*[@data-test="subtotal-label"]',
    tax: '//*[@data-test="tax-label"]',
    total: '//*[@data-test="total-label"]',
    completeHeader: '//*[@data-test="complete-header"]',
  },
} as const;