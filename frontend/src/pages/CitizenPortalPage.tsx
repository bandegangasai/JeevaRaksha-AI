import React, { useState, useEffect } from 'react';
import { 
  ShieldAlert, 
  AlertTriangle, 
  Users, 
  Plus, 
  Trash2, 
  HeartPulse, 
  Save, 
  PhoneCall, 
  Clock, 
  CheckCircle2, 
  MapPin 
} from 'lucide-react';
import { EmergencyContact, User, Incident } from '../types';
import { api } from '../services/api';

interface CitizenPortalPageProps {
  currentUser: User | null;
  onOpenSOS: () => void;
}

export const CitizenPortalPage: React.FC<CitizenPortalPageProps> = ({
  currentUser,
  onOpenSOS,
}) => {
  const [contacts, setContacts] = useState<EmergencyContact[]>([]);
  const [bloodGroup, setBloodGroup] = useState(currentUser?.blood_group || 'O+');
  const [emergencyNotes, setEmergencyNotes] = useState(currentUser?.emergency_notes || '');
  const [phoneNumber, setPhoneNumber] = useState(currentUser?.phone_number || '');
  const [isSaving, setIsSaving] = useState(false);
  const [savedSuccess, setSavedSuccess] = useState(false);

  // New Contact Form
  const [newContactName, setNewContactName] = useState('');
  const [newContactRelation, setNewContactRelation] = useState('Family');
  const [newContactPhone, setNewContactPhone] = useState('');
  const [newContactEmail, setNewContactEmail] = useState('');
  const [isAddingContact, setIsAddingContact] = useState(false);

  useEffect(() => {
    if (currentUser) {
      setBloodGroup(currentUser.blood_group || 'O+');
      setEmergencyNotes(currentUser.emergency_notes || '');
      setPhoneNumber(currentUser.phone_number || '');
      api.getContacts().then(setContacts).catch(console.error);
    }
  }, [currentUser]);

  const handleSaveProfile = async () => {
    setIsSaving(true);
    try {
      await api.updateProfile({
        blood_group: bloodGroup,
        emergency_notes: emergencyNotes,
        phone_number: phoneNumber,
      });
      setSavedSuccess(true);
      setTimeout(() => setSavedSuccess(false), 3000);
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to update safety profile');
    } finally {
      setIsSaving(false);
    }
  };

  const handleAddContact = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newContactName || !newContactPhone) return;

    try {
      const added = await api.addContact({
        name: newContactName,
        relationship_type: newContactRelation,
        phone_number: newContactPhone,
        email: newContactEmail || undefined,
        is_primary: contacts.length === 0,
        notify_sms: true,
        notify_email: true,
      });
      setContacts([...contacts, added]);
      setNewContactName('');
      setNewContactPhone('');
      setNewContactEmail('');
      setIsAddingContact(false);
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to add emergency contact');
    }
  };

  const handleDeleteContact = async (id: string) => {
    try {
      await api.deleteContact(id);
      setContacts(contacts.filter((c) => c.id !== id));
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-8 pb-16">
      {/* Citizen Hero Banner */}
      <div className="relative overflow-hidden p-6 sm:p-8 rounded-3xl bg-gradient-to-r from-red-950/70 via-gray-900 to-gray-900 border border-red-900/40 shadow-2xl flex flex-col md:flex-row items-center justify-between gap-6">
        <div className="space-y-2 text-center md:text-left">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-red-950 text-red-400 text-xs font-semibold border border-red-800">
            <AlertTriangle className="w-3.5 h-3.5" />
            <span>Citizen Emergency Rapid Safety Portal</span>
          </div>
          <h2 className="text-2xl sm:text-3xl font-black text-white">One-Tap Emergency Response</h2>
          <p className="text-xs sm:text-sm text-gray-300 max-w-xl">
            In an urgent road crisis or medical emergency, trigger an immediate SOS with your live GPS coordinates, medical profile, and automatic notification to your registered family contacts.
          </p>
        </div>

        <button
          onClick={onOpenSOS}
          className="px-8 py-4 rounded-2xl bg-gradient-to-r from-red-600 via-rose-600 to-red-600 hover:from-red-500 hover:to-rose-500 text-white font-black text-base shadow-2xl shadow-red-600/50 hover:shadow-red-600/70 transition-all transform hover:scale-105 active:scale-95 flex items-center gap-3 shrink-0"
        >
          <AlertTriangle className="w-6 h-6 animate-bounce" />
          <span>TRIGGER ONE-TAP SOS</span>
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Left Column: Personal Safety & Medical Profile */}
        <div className="lg:col-span-6 space-y-6">
          <div className="p-6 rounded-2xl bg-gray-900 border border-gray-800 shadow-xl space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-gray-800">
              <div className="flex items-center gap-2">
                <HeartPulse className="w-5 h-5 text-rose-400" />
                <h3 className="text-sm font-bold text-white uppercase tracking-wider">Medical & Personal Safety Profile</h3>
              </div>
              {savedSuccess && (
                <span className="text-xs font-semibold text-emerald-400 flex items-center gap-1">
                  <CheckCircle2 className="w-3.5 h-3.5" /> Saved
                </span>
              )}
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-gray-300 mb-1">Registered Phone Number</label>
                <input
                  type="text"
                  value={phoneNumber}
                  onChange={(e) => setPhoneNumber(e.target.value)}
                  placeholder="+91 98765 43210"
                  className="w-full px-3 py-2 rounded-xl bg-gray-950 border border-gray-800 text-xs text-white placeholder-gray-500 focus:outline-none focus:border-emerald-500"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-300 mb-1">Blood Group</label>
                <select
                  value={bloodGroup}
                  onChange={(e) => setBloodGroup(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-gray-950 border border-gray-800 text-xs text-white focus:outline-none focus:border-emerald-500"
                >
                  <option>O+</option>
                  <option>O-</option>
                  <option>A+</option>
                  <option>A-</option>
                  <option>B+</option>
                  <option>B-</option>
                  <option>AB+</option>
                  <option>AB-</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-300 mb-1">Emergency Medical Notes & Allergies</label>
                <textarea
                  rows={3}
                  value={emergencyNotes}
                  onChange={(e) => setEmergencyNotes(e.target.value)}
                  placeholder="e.g. Asthmatic, carries emergency inhaler, allergic to penicillin..."
                  className="w-full px-3 py-2 rounded-xl bg-gray-950 border border-gray-800 text-xs text-white placeholder-gray-500 focus:outline-none focus:border-emerald-500"
                />
              </div>

              <button
                onClick={handleSaveProfile}
                disabled={isSaving}
                className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold transition active:scale-95 disabled:opacity-50"
              >
                <Save className="w-4 h-4" />
                <span>{isSaving ? 'Saving Profile...' : 'Save Safety Profile'}</span>
              </button>
            </div>
          </div>
        </div>

        {/* Right Column: Emergency Contacts */}
        <div className="lg:col-span-6 space-y-6">
          <div className="p-6 rounded-2xl bg-gray-900 border border-gray-800 shadow-xl space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-gray-800">
              <div className="flex items-center gap-2">
                <Users className="w-5 h-5 text-emerald-400" />
                <h3 className="text-sm font-bold text-white uppercase tracking-wider">Emergency Contacts</h3>
              </div>
              <button
                onClick={() => setIsAddingContact(!isAddingContact)}
                className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-gray-800 hover:bg-gray-700 text-emerald-400 text-xs font-semibold border border-gray-700 transition"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>Add Contact</span>
              </button>
            </div>

            {/* Add Contact Form */}
            {isAddingContact && (
              <form onSubmit={handleAddContact} className="p-4 rounded-xl bg-gray-950 border border-gray-800 space-y-3 animate-fadeIn">
                <h4 className="text-xs font-bold text-gray-200">New Emergency Contact</h4>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <input
                      type="text"
                      placeholder="Full Name *"
                      required
                      value={newContactName}
                      onChange={(e) => setNewContactName(e.target.value)}
                      className="w-full px-3 py-1.5 rounded-lg bg-gray-900 border border-gray-700 text-xs text-white"
                    />
                  </div>
                  <div>
                    <select
                      value={newContactRelation}
                      onChange={(e) => setNewContactRelation(e.target.value)}
                      className="w-full px-3 py-1.5 rounded-lg bg-gray-900 border border-gray-700 text-xs text-white"
                    >
                      <option>Spouse</option>
                      <option>Parent</option>
                      <option>Sibling</option>
                      <option>Child</option>
                      <option>Friend</option>
                      <option>Physician</option>
                    </select>
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <input
                      type="tel"
                      placeholder="Phone Number *"
                      required
                      value={newContactPhone}
                      onChange={(e) => setNewContactPhone(e.target.value)}
                      className="w-full px-3 py-1.5 rounded-lg bg-gray-900 border border-gray-700 text-xs text-white"
                    />
                  </div>
                  <div>
                    <input
                      type="email"
                      placeholder="Email Address"
                      value={newContactEmail}
                      onChange={(e) => setNewContactEmail(e.target.value)}
                      className="w-full px-3 py-1.5 rounded-lg bg-gray-900 border border-gray-700 text-xs text-white"
                    />
                  </div>
                </div>
                <div className="flex justify-end gap-2 pt-2">
                  <button
                    type="button"
                    onClick={() => setIsAddingContact(false)}
                    className="px-3 py-1 rounded-lg bg-gray-800 text-gray-300 text-xs font-medium"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="px-3 py-1 rounded-lg bg-emerald-600 text-white text-xs font-bold"
                  >
                    Save Contact
                  </button>
                </div>
              </form>
            )}

            {/* Contacts List */}
            <div className="space-y-3">
              {contacts.length === 0 ? (
                <p className="text-xs text-gray-500 text-center py-4">No emergency contacts registered yet.</p>
              ) : (
                contacts.map((c) => (
                  <div
                    key={c.id}
                    className="p-3.5 rounded-xl bg-gray-950/70 border border-gray-800 flex items-center justify-between gap-3 hover:border-gray-700 transition"
                  >
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-bold text-gray-100">{c.name}</span>
                        <span className="text-[10px] px-1.5 py-0.2 rounded bg-gray-800 text-gray-300 font-mono">
                          {c.relationship_type}
                        </span>
                        {c.is_primary && (
                          <span className="text-[9px] px-1.5 py-0.2 rounded bg-emerald-950 text-emerald-400 font-bold border border-emerald-800">
                            PRIMARY
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-gray-400 font-mono mt-1">{c.phone_number}</p>
                      {c.email && <p className="text-[11px] text-gray-500 mt-0.5">{c.email}</p>}
                    </div>

                    <button
                      onClick={() => handleDeleteContact(c.id)}
                      className="p-2 rounded-lg text-gray-500 hover:text-red-400 hover:bg-gray-800 transition"
                      title="Delete Contact"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
