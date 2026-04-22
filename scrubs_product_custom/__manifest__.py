{
    'name': 'Product Mandatory Fields',
    'version': '1.0',
    'summary': 'Create and Make these fields Mandatory Barcode, Product Code, Description and  Expiry Date',
    'category': 'Custom',
    'description': """
        This module customizes the Product form in Inventory:
        - Makes Barcode required
        - Makes Internal Reference (Product Code) required
        - Makes Description required
        - Adds Expiry Date field and Product Code makes it mandatory
    """,
    'author': 'Muthulakshmi G',
    'depends': ['product'],
    'data': [
        'views/product_fields_changes.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}