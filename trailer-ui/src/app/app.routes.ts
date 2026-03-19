import { Routes } from '@angular/router';
import { RepairForm } from './components/repair-form/repair-form';
import { RepairList } from './components/repair-list/repair-list';

export const routes: Routes = [
  { path: '', redirectTo: 'repairs', pathMatch: 'full' },
  { path: 'repairs', component: RepairList },
  { path: 'repairs/new', component: RepairForm },
];
