from odoo import models, fields, api


class HmsPatient(models.Model):
    _name = 'hms.patient'
    _description = 'HMS Patient'
    _rec_name = 'first_name'

    first_name = fields.Char(string='First Name', required=True)
    last_name = fields.Char(string='Last Name', required=True)
    birth_date = fields.Date(string='Birth Date')
    history = fields.Html(string='History')
    cr_ratio = fields.Float(string='CR Ratio')
    blood_type = fields.Selection([
        ('a', 'A'),
        ('b', 'B'),
        ('ab', 'AB'),
        ('o', 'O'),
    ], string='Blood Type')
    pcr = fields.Boolean(string='PCR')
    image = fields.Image(string='Image')
    address = fields.Text(string='Address')
    age = fields.Integer(string='Age')

    department_id = fields.Many2one('hms.department', string='Department', domain=[('is_opened', '=', True)])
    department_capacity = fields.Integer(string='Department Capacity', related='department_id.capacity', readonly=True)

    doctor_ids = fields.Many2many('hms.doctor', string='Doctors')

    log_ids = fields.One2many('hms.patient.log', 'patient_id', string='Log History')

    state = fields.Selection([
        ('undetermined', 'Undetermined'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('serious', 'Serious'),
    ], string='State', default='undetermined', required=True, tracking=True)

    @api.onchange('department_id')
    def _onchange_department_id(self):
        if self.department_id and not self.department_id.is_opened:
            self.department_id = False
            return {
                'warning': {
                    'title': 'Closed Department',
                    'message': 'You cannot choose a closed department!',
                }
            }

    @api.onchange('pcr', 'cr_ratio')
    def _onchange_pcr(self):
        if self.pcr and not self.cr_ratio:
            return {
                'warning': {
                    'title': 'CR Ratio Required',
                    'message': 'CR Ratio is mandatory when PCR is checked!',
                }
            }

    @api.onchange('age')
    def _onchange_age(self):
        if self.age and self.age < 30:
            self.pcr = True
            return {
                'warning': {
                    'title': 'PCR Checked',
                    'message': 'PCR has been automatically checked because the age is lower than 30.',
                }
            }

    def write(self, vals):
        if 'state' in vals:
            new_state = dict(self._fields['state'].selection).get(vals['state'])
            for rec in self:
                self.env['hms.patient.log'].create({
                    'patient_id': rec.id,
                    'description': 'State changed to %s' % new_state,
                })
        return super().write(vals)
