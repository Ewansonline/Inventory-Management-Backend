from decimal import Decimal

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Category, InventoryItem, Supplier


class InventoryItemModelTests(APITestCase):
	def test_is_low_stock_when_quantity_reaches_reorder_level(self):
		item = InventoryItem.objects.create(
			name='Keyboard',
			sku='KEY-001',
			quantity=10,
			reorder_level=10,
			unit_price=Decimal('25.00'),
		)

		self.assertTrue(item.is_low_stock)

	def test_is_low_stock_is_false_above_reorder_level(self):
		item = InventoryItem.objects.create(
			name='Mouse',
			sku='MOU-001',
			quantity=11,
			reorder_level=10,
			unit_price=Decimal('15.00'),
		)

		self.assertFalse(item.is_low_stock)


class InventoryApiTests(APITestCase):
	def setUp(self):
		self.category = Category.objects.create(name='Peripherals')
		self.supplier = Supplier.objects.create(
			name='Acme Supplies',
			contact_email='sales@acme.example',
		)
		self.item = InventoryItem.objects.create(
			name='Keyboard',
			sku='KEY-002',
			category=self.category,
			supplier=self.supplier,
			quantity=2,
			reorder_level=5,
			unit_price=Decimal('25.00'),
		)

	def test_anonymous_users_can_read_items_with_related_details(self):
		response = self.client.get(reverse('inventoryitem-list'))

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertEqual(response.data[0]['category_detail']['name'], 'Peripherals')
		self.assertEqual(response.data[0]['supplier_detail']['name'], 'Acme Supplies')
		self.assertTrue(response.data[0]['is_low_stock'])

	def test_anonymous_users_cannot_create_items(self):
		response = self.client.post(reverse('inventoryitem-list'), {
			'name': 'Monitor',
			'sku': 'MON-001',
			'quantity': 1,
			'unit_price': '100.00',
		})

		self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

	def test_authenticated_users_can_create_items(self):
		self.client.force_authenticate(user=self._create_user())
		response = self.client.post(reverse('inventoryitem-list'), {
			'name': 'Monitor',
			'sku': 'MON-001',
			'category': self.category.pk,
			'supplier': self.supplier.pk,
			'quantity': 3,
			'unit_price': '100.00',
		})

		self.assertEqual(response.status_code, status.HTTP_201_CREATED)
		self.assertTrue(InventoryItem.objects.filter(sku='MON-001').exists())

	def _create_user(self):
		from django.contrib.auth.models import User

		return User.objects.create_user(username='manager', password='password')
