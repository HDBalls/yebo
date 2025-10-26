import time
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta


class LifeGroupInsurance(models.TransientModel):
    _name = "group.insurance.wizard"
    _description = "Group Insurance Wizard"

    full_name = fields.Char('Full Name')
    group_name = fields.Char('Group Name')
    cover_name = fields.Char('Cover Name')
    date_of_birth = fields.Date('Date of Birth')
    photo_field = fields.Binary('Photograph')
    street = fields.Char('Street')
    street2 = fields.Char('Street 2')
    email_address = fields.Char('Email')
    mobile = fields.Char('Mobile')
    lga_id = fields.Many2one('res.country.state.lga', 'LGA', store=True, domain="[('state_id', '=', state_id)]")
    state_id = fields.Many2one('res.country.state', store=True, domain="[('country_id', '=', 'Nigeria')]", string='State')
    attachment_ids = fields.Many2many('ir.attachment', 'insurance_wizard_group_rel', 'id', 'attachment_id', string="Add Attachments", help="Any attachments related to the asset.")
    c_relationship = fields.Many2one('lov.others.type', string='Relationship', required=False, domain="[('lov_type', '=', 'dependant_relationship')]", default=lambda self: self.env[
                                   'lov.others.type'].search([('char_filter', '=', 'group'), ('lov_type', '=', 'dependant_relationship')], limit=1))
    c_relationship_name = fields.Char(related='c_relationship.name')
    relationship_gender = fields.Selection([('male', 'Male'), ('female', 'Female')], string='Gender')
    processed = fields.Boolean('Processed', default=False)
    for_edit = fields.Boolean('For Edit', default=False)
    description = fields.Html('Description')
    asset_value = fields.Float('Asset Value')
    currency_id = fields.Many2one('res.currency', 'Currency', default=lambda self: self.env.company.currency_id.id,
                                  required=True)
    company_id = fields.Many2one('res.company', 'Company', default=lambda self: self.env.company.id)
    quotation_id = fields.Many2one('sale.order', string='Quotation')
    quotation_id_terms = fields.Html(related='quotation_id.product_terms')
    quotation_id_company = fields.Many2one(related='quotation_id.partner_company_id')
    quotation_id_form = fields.Char(related='quotation_id.product_form_view')
    quotation_id_product_name = fields.Char(related='quotation_id.product_name')
    use_other_parameters = fields.Boolean(related='quotation_id.use_other_parameters')
    product_id_asset = fields.Many2one(related='quotation_id.product_id_asset')
    include_asset = fields.Boolean('Include', default=True)
    premium = fields.Float('Premium')
    riders = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'riders')]",
                             string='Riders')
    riders_name = fields.Char(related='riders.name')
    riders_product = fields.Char(related='riders.char_filter')
    basic_salary = fields.Float('Basic Salary')
    member_job = fields.Many2one('occupation.names', string='Job Description')
    housing_component = fields.Float(' - Housing')
    transport_component = fields.Float('- Transport')

    sub_asset_id = fields.Many2one('product.sub.assets', string='Family Member')
    sub_asset_id_form = fields.Char(related='sub_asset_id.product_sub_asset_form')
    sub_asset_id_quotation_id = fields.Many2one(related='sub_asset_id.quotation_id')

    def action_write_group_details(self):
        dependant_product = self.env['product.template'].with_user(1).search([('sub_asset_type', '=', 'GroupLife'), ('company_id', '=', self.quotation_id_company.id)], limit=1)
        # so_id = self.env['sale.order'].search([('partner_id', '=', 'GroupLife'), ('company_id', '=', self.quotation_id_company.id)], limit=1)
        comment = False
        record_values = {
            'quotation_id': self.quotation_id.id,
            'c_relationship': self.c_relationship.id,
            'full_name': self.full_name,
            'date_of_birth': self.date_of_birth,
            'street': self.street,
            'street2': self.street2,
            'email_address': self.email_address,
            'mobile': self.mobile,
            'lga_id': self.lga_id.id,
            'state_id': self.state_id.id,
            'relationship_gender': self.relationship_gender,
            'product_id_sub_asset': dependant_product.id,
            'include_asset': self.include_asset,
            'photo_field': self.photo_field,
            'attachment_ids': self.attachment_ids,
            'asset_value': self.asset_value,
            'premium': self.premium,
            'riders': self.riders.id,
            'basic_salary': self.basic_salary,
            'member_job': self.member_job.id,
            'housing_component': self.housing_component,
            'transport_component': self.transport_component
        }
        if self.asset_value > 60000000:
            comment = 'Requires a medical.'
        if not self.for_edit:
            dependant = self.sub_asset_id.with_user(1).create(record_values)
            dependant.write({
                'for_edit': True,
                'unique_id': self.id,
                'comments': comment
            })
            self.write({
                'for_edit': True
            })
        else:
            # print(str('FOR EDIT: ') + str(self.id))
            dependant = self.env['product.sub.assets'].with_user(1).search([('unique_id', '=', self.id), ('quotation_id', '=', self.quotation_id.id)], limit=1)
            if dependant:
                dependant.with_user(1).write(record_values)

        form_view = self.quotation_id_form
        if not form_view:
            raise UserError('There is no form. Contact Support')
        else:
            # self.action_return_to_import_members_view()
            # form_view = "call_reports.noortakaful_insurance_details_group_life_popup_form"
            # form_view_id = self.env.ref(form_view).id
            # return {'name': 'Policy Details',
            #         'type': 'ir.actions.act_window',
            #         'view_type': 'tree',
            #         'res_model': 'sale.order',
            #         'view_mode': 'tree',
            #         'view_id': form_view_id,
            #         # 'target': 'new',
            #         'res_id': self.quotation_id.id
            #         }
            form_view_id = self.env.ref(form_view).id
            return {'name': 'Member Details',
                    'type': 'ir.actions.act_window',
                    'view_type': 'form',
                    'res_model': 'sale.order',
                    'view_mode': 'form',
                    'view_id': form_view_id,
                    'target': 'new',
                    'res_id': int(self.quotation_id)
                    }

    def action_add_member(self):
        dependent = self.env['res.partner']
        dependent.create({
            'parent_id': self.partner_id.id,
            'name': self.full_name,
            'date_of_birth': self.date_of_birth,
            'c_relationship': self.c_relationship.id,
            'relationship_gender': self.relationship_gender,
            'assured_amount': self.asset_value,
            'riders': self.riders.id,
            'dependant': True,
            'image_1920': self.photo_field
            })
        self.write({
            'processed': True
        })

    def action_cancel_group_details(self):
        form_view = self.sub_asset_id_form
        if not form_view:
            raise UserError('There is no form. Contact Support')
        else:
            form_view_id = self.env.ref(form_view).id
            return {'name': 'Member Details',
                    'type': 'ir.actions.act_window',
                    'view_type': 'form',
                    'res_model': 'sale.order',
                    'view_mode': 'form',
                    'view_id': form_view_id,
                    'target': 'new',
                    'res_id': int(self.sub_asset_id_quotation_id)
                    }

    def action_compute_premium(self):
        proposed_cost = 0
        lga_weight = 0
        job_weight = 0
        lga = self.env['res.country.state.lga'].with_user(1).search([('id', '=', self.lga_id.id)], limit=1)
        job = self.env['occupation.names'].with_user(1).search([('id', '=', self.member_job.id)], limit=1)

        today = date.today()
        birth_date = self.date_of_birth
        if not birth_date:
            raise UserError('Date of Birth is required to calculate eligibility. You can exclude the record and save to continue later.')
        else:
            start_date = datetime.strptime(str(today), "%Y-%m-%d")
            end_date = datetime.strptime(str(birth_date), "%Y-%m-%d")
            age = abs(int(relativedelta(end_date, start_date).years))
            if age > 65 or age < 18:
                if self.include_asset:
                    raise UserError('Ineligible based on age. Exclude the record and save to continue later.')
        if lga:
            if lga.num_sales > 0:
                lga_weight = (lga.num_lost + lga.num_stolen) / lga.num_sales
            else:
                lga_weight = 0
        if job:
            job_weight = job.risk / 100
        if self.product_id_asset.range_lines:
            get_sub_range = self.env['product.ranges'].search(
                [('parent_product', '=', self.product_id_asset.id), ('child_name', '=', self.riders_name)], limit=1)
            if get_sub_range:
                proposed_cost = ((get_sub_range.surcharge_percentage / 100) * self.asset_value)
        if self.use_other_parameters:
            premium = proposed_cost + (proposed_cost * job_weight) + (proposed_cost * lga_weight) + ((self.basic_salary * 0.009) + (self.housing_component * 0.01) + (self.transport_component * 0.01)) / 12
        else:
            premium = proposed_cost

        self.write({
            'premium': premium
        })
        if not self.group_name:
            form_view = "call_reports.insurance_details_group_popup_form_inside_wizard"
            form_view_id = self.env.ref(form_view).id
            return {'name': 'Member Details',
                    'type': 'ir.actions.act_window',
                    'view_type': 'form',
                    'res_model': 'group.insurance.wizard',
                    'view_mode': 'form',
                    'view_id': form_view_id,
                    'target': 'new',
                    'res_id': self.id
                    }

    def action_return_to_import_members_view(self):
        form_view = "call_reports.noortakaful_insurance_details_group_life_popup_form"
        form_view_id = self.env.ref(form_view).id
        print('ENTERED THE LAST RETURN FORM')
        print(form_view_id)
        return {'name': 'Policy Details',
                'type': 'ir.actions.act_window',
                'view_type': 'tree',
                'res_model': 'sale.order',
                'view_mode': 'tree',
                'view_id': form_view_id,
                # 'target': 'new',
                'res_id': self.quotation_id
                }











