from odoo import _, api, models, fields, SUPERUSER_ID


class CustomerAssets(models.Model):
    _name = 'customer.assets'
    _description = 'Customer Assets'

    name = fields.Char(string='Name', required=True, copy=False,
                       readonly=True, index=True, default=lambda self: _('New'))
    partner_id = fields.Many2one('res.partner', string='Customer', store=True)
    company_id = fields.Many2one(related='partner_id.company_id', store=True)
    count_assets = fields.Integer(related='partner_id.count_assets')
    policy_id = fields.Many2one('insurance.policy', string='Policy', store=True)
    asset_type = fields.Many2one('product.sub.type', string='Type', required=True)
    asset_type_name = fields.Char(related='asset_type.name', string='Asset Name')
    asset_sub_type = fields.Char('Attribute')
    asset_value = fields.Float('Asset Value')
    currently_insured = fields.Boolean('Currently Insured')
    sales_order = fields.Many2one('sale.order', string='SO', required=True)
    currency_id = fields.Many2one('res.currency', string='Currency', required=True,
                                  default=126)

    # VEHICLES
    vehicle_brand = fields.Many2one('car.vehicle.model.brand', string='Brand_id')
    vehicle_brand_name = fields.Char(related='vehicle_brand.name', string='Brand')
    vehicle_model = fields.Many2one('car.vehicle.model', string='Model Id')
    vehicle_model_name = fields.Char(related='vehicle_model.name', string='Model')
    vehicle_type = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'vehicle_type')]", string='Vehicle Type')
    vehicle_usage = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'vehicle_usage')]", string='Vehicle Usage', store=True)
    license_plate = fields.Char('License Plate', help='Vehicle license plate')
    vin_sn = fields.Char('Chassis Number', store=True)
    manufacture_year = fields.Char(string='Year of Manufacture')
    image_128 = fields.Binary(related='vehicle_brand.image_128')

    # GADGETS
    gadget_manufacturer = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'gadget_manufacturer')]",
                                   string='Gadget Manufacturer')
    gadget_type = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'gadget_type')]",
                                          string='Gadget Type')
    gadget_serial_number = fields.Char('Serial Number/IMEI',
                                       help='For a phone, this should be the IMEI number. For other gadgets, this should be the device serial number. You can get this by dialing *#06#',
                                       copy=False)
    product_name = fields.Char('Gadget Type')

    def compute_count_insured(self):
        for record in self:
            record.insure_count = self.env['account.move'].search_count(
                [('partner_id', '=', record.partner_id.id), ('invoice_origin', '=', record.policy_id.name), ('invoice_origin', '!=', False)])

    insure_count = fields.Integer(compute='compute_count_insured', string='Renewals')


