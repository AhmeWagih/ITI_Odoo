from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError


class ResPartner(models.Model):
    _inherit = 'res.partner'

    related_patient_id = fields.Many2one('hms.patient', string='Related Patient')
    vat = fields.Char(string='Tax ID', required=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('vat'):
                raise ValidationError("Tax ID field is mandatory for CRM Customers.")
        return super(ResPartner, self).create(vals_list)

    def write(self, vals):
        if 'vat' in vals and not vals['vat']:
            raise ValidationError("Tax ID field is mandatory for CRM Customers.")
        return super(ResPartner, self).write(vals)

    @api.constrains('related_patient_id')
    def _check_related_patient_email(self):
        for partner in self:
            if partner.related_patient_id and partner.related_patient_id.email:
                # Find if there is another partner with the same email as the related patient
                duplicate = self.search([
                    ('email', '=', partner.related_patient_id.email),
                    ('id', '!=', partner.id)
                ])
                if duplicate:
                    raise ValidationError(
                        "Cannot link to this patient. The patient's email (%s) is already assigned to a different customer." % partner.related_patient_id.email
                    )

    def unlink(self):
        for partner in self:
            if partner.related_patient_id:
                raise UserError(
                    "You cannot delete a customer that is linked to a patient."
                )
        return super(ResPartner, self).unlink()
