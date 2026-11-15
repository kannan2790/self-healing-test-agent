import type { Page } from '@playwright/test';
import { L } from '../locators/selectors';

export class CartPage {
  constructor(private readonly page: Page) {}

  async itemNames(): Promise<string[]> {
    return this.page.locator(L.cart.itemName).allTextContents();
  }

  async checkout(): Promise<void> {
    await this.page.locator(L.cart.checkout).click();
  }
}