import type { Page, Locator } from '@playwright/test';
import { L } from '../locators/selectors';

export type Product = keyof typeof L.products;
export type SortOption = 'az' | 'za' | 'lohi' | 'hilo';

export class InventoryPage {
  readonly title: Locator;
  readonly cartBadge: Locator;

  constructor(private readonly page: Page) {
    this.title = page.locator(L.header.title);
    this.cartBadge = page.locator(L.header.cartBadge);
  }

  async sortBy(option: SortOption): Promise<void> {
    await this.page.locator(L.inventory.sort).selectOption(option);
  }

  async itemNames(): Promise<string[]> {
    return this.page.locator(L.inventory.itemName).allTextContents();
  }

  async itemPrices(): Promise<number[]> {
    const texts = await this.page.locator(L.inventory.itemPrice).allTextContents();
    return texts.map((t) => Number(t.replace('$', '')));
  }

  async addToCart(product: Product): Promise<void> {
    await this.page.locator(L.inventory.addToCartButton(L.products[product])).click();
  }

  async removeFromCart(product: Product): Promise<void> {
    await this.page.locator(L.inventory.removeFromCartButton(L.products[product])).click();
  }

  async openCart(): Promise<void> {
    await this.page.locator(L.header.cartLink).click();
  }

  async logout(): Promise<void> {
    await this.page.locator(L.header.menuButton).click();
    await this.page.locator(L.header.logout).click();
  }
}