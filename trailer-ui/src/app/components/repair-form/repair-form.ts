import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { NgIf } from '@angular/common';
import { RepairService, RepairRecord } from '../../services/repair';

@Component({
  selector: 'app-repair-form',
  imports: [FormsModule, RouterLink, NgIf],
  templateUrl: './repair-form.html',
  styleUrl: './repair-form.css',
})
export class RepairForm {
  record: RepairRecord = {
    trailer_number: '',
    trailer_location: '',
    destination: '',
    shipment_number: '',
    carrier: '',
    current_location: '',
    driver_name: '',
    driver_phone: '',
    repair_description: '',
    parts_used: '',
    mechanic: '',
    cost: 0,
    status: 'pending',
    notes: '',
  };

  saving = false;
  success = false;
  error = '';

  constructor(private repairService: RepairService, private router: Router) {}

  submit() {
    this.saving = true;
    this.error = '';
    this.repairService.createRepair(this.record).subscribe({
      next: () => {
        this.saving = false;
        this.success = true;
        setTimeout(() => this.router.navigate(['/repairs']), 1500);
      },
      error: (err) => {
        this.saving = false;
        this.error = 'Failed to save record. Is the API running?';
      }
    });
  }
}
