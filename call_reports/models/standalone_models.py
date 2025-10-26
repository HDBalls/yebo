from odoo import _, api, models, fields, SUPERUSER_ID


class Hospitals(models.Model):
    _name = 'hospitals.lga'
    _description = 'Hospitals in Local Governments'

    state_id = fields.Many2one('res.country.state', store=True, string='LGA')
    name = fields.Char('Hospital Name', store=True)
    company_id = fields.Many2one('res.company', string='Company', store=True)

class OccupationNames(models.Model):
    _name = 'occupation.names'
    _description = 'Occupations'

    name = fields.Char(string='Name', required=True)
    risk = fields.Integer(string='Risk')
    company_id = fields.Many2one('res.company', 'Company')

class NationalityNames(models.Model):
    _name = 'nationality.names'
    _description = 'Nationality'

    name = fields.Char(string='Name', required=True)

class IssuingountryNames(models.Model):
    _name = 'issuingcountry.names'
    _description = 'Issuing Country'

    name = fields.Char(string='Name', required=True)

class LOVTypes(models.Model):
    _name = 'lov.others.type'
    _description = 'Other Types'

    name = fields.Char(string='Name', required=True)
    lic_name = fields.Char(string='LIC Name')
    lov_type = fields.Char(string='Type', required=True)
    company_id = fields.Many2one('res.company', 'Company')
    product_id = fields.Many2one('product.template', 'Product')
    many2one_id = fields.Many2one('lov.others.type', 'Filter')
    boolean_filter = fields.Boolean(string='Bool Filter')
    char_filter = fields.Char(string='Char Filter')
    numeric_filter = fields.Float(string='Float Filter')
    integer_filter = fields.Integer(string='Integer Filter')

class AirportNames(models.Model):
    _name = 'airport.names'
    _description = 'Airports'

    name = fields.Char(string='Name', required=True)
    country_id = fields.Many2one('res.country', store=True, string='Country')
    local = fields.Boolean(string='Local')

class AirlineNames(models.Model):
    _name = 'airline.names'
    _description = 'Airlines'

    name = fields.Char(string='Name', required=True)
    local = fields.Boolean(string='Local')

class SeaportNames(models.Model):
    _name = 'seaport.names'
    _description = 'Seaports'

    name = fields.Char(string='Name', required=True)
    local = fields.Boolean(string='Local')

class Models(models.Model):
    _name = 'car.vehicle.model'
    _description = 'Models'

    name = fields.Char(string='Name', required=True)
    car_brand_id = fields.Many2one('car.vehicle.model.brand', string='Brand')
    vehicle_type = fields.Char('Type')

class Brands(models.Model):
    _name = 'car.vehicle.model.brand'
    _description = 'Brands'

    name = fields.Char(string='Name', required=True)
    image_128 = fields.Binary(string='Image')


class InvestigationStage(models.Model):
    _name = 'investigation.stage'
    _description = 'Investigation Stages'
    _order = 'sequence, id'

    name = fields.Char('Name')
    active = fields.Boolean(default=True)
    sequence = fields.Integer(default=50)
    color = fields.Integer(string="Color", default=6)
    closing_stage = fields.Boolean('Closing Stage', default=False)
    folded = fields.Boolean('Folded in Kanban', default=False)

# class MailActivity(models.Model):
#     _inherit = 'mail.activity'
#
#     activity_parent_type = fields.Char()




