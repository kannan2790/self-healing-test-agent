import type { Page, Locator } from '@playwright/test';
import { L } from '../locators/selectors';

export class CheckoutPage {
  readonly error: Locator;
  readonly subtotal: Locator;
  readonly tax: Locator;
  readonly total: Locator;
  readonly completeHeader: Locator;

  constructor(private readonly page: Page) {
    this.error = page.locator(L.checkout.error);
    this.subtotal = page.locator(L.checkout.subtotal);
    this.tax = page.locator(L.checkout.tax);
    this.total = page.locator(L.checkout.total);
    this.completeHeader = page.locator(L.checkout.completeHeader);
  }

  async submitInfo(firstName: string, lastName: string, postalCode: string): Promise<void> {
    await this.page.locator(L.checkout.firstName).fill(firstName);
    await this.page.locator(L.checkout.lastName).fill(lastName);
    await this.page.locator(L.checkout.postalCode).fill(postalCode);
    await this.page.locator(L.checkout.continue).click();
  }

  async finish(): Promise<void> {
    await this.page.locator(L.checkout.finish).click();
  }
}