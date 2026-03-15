"use client";

import { useState, useEffect } from "react";
import Modal from "./Modal";
import { getAdminKey, setAdminKey, clearAdminKey } from "@/app/admin/lib";

const TRACES_KEY = "airm_traces_api_key";

interface KeyModalProps {
  isOpen: boolean;
  onClose: () => void;
  type: "admin" | "project";
}

export default function KeyModal({ isOpen, onClose, type }: KeyModalProps) {
  const [value, setValue] = useState("");
  const [isSaved, setIsSaved] = useState(false);

  useEffect(() => {
    if (isOpen) {
      const stored = type === "admin" 
        ? getAdminKey() 
        : window.sessionStorage.getItem(TRACES_KEY);
      setValue(stored || "");
      setIsSaved(!!stored);
    }
  }, [isOpen, type]);

  const handleSave = () => {
    if (type === "admin") {
      setAdminKey(value);
    } else {
      window.sessionStorage.setItem(TRACES_KEY, value.trim());
    }
    setIsSaved(true);
    onClose();
    // Dispatch event to notify other components (like Topbar or Traces page)
    window.dispatchEvent(new Event("airm-keys-updated"));
  };

  const handleClear = () => {
    if (type === "admin") {
      clearAdminKey();
    } else {
      window.sessionStorage.removeItem(TRACES_KEY);
    }
    setValue("");
    setIsSaved(false);
    onClose();
    window.dispatchEvent(new Event("airm-keys-updated"));
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={type === "admin" ? "Enter Admin Key" : "Enter Project Key"}
    >
      <div className="airm-field airm-mb-md">
        <label htmlFor="key_input">
          {type === "admin" 
            ? "Key from ADMIN_API_KEY (backend)" 
            : "Project API key (airm_...)"}
        </label>
        <input
          id="key_input"
          type="password"
          className="airm-input airm-input-full"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder={type === "admin" ? "admin_secret_..." : "airm_..."}
        />
      </div>
      
      <div style={{ display: "flex", gap: "var(--space-sm)", justifyContent: "flex-end" }}>
        {isSaved && (
          <button className="airm-btn airm-btn-ghost" onClick={handleClear}>
            Effacer
          </button>
        )}
        <button className="airm-btn airm-btn-primary" onClick={handleSave}>
          Enregistrer
        </button>
      </div>
    </Modal>
  );
}
