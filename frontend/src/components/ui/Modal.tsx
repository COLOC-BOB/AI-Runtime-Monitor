"use client";

import React, { useEffect } from "react";

interface ModalProps {
  isOpen: boolean;
  onClose: () => void;
  title: string;
  children: React.ReactNode;
}

export default function Modal({ isOpen, onClose, title, children }: ModalProps) {
  useEffect(() => {
    const handleEsc = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    if (isOpen) {
      document.addEventListener("keydown", handleEsc);
      document.body.style.overflow = "hidden";
    }
    return () => {
      document.removeEventListener("keydown", handleEsc);
      document.body.style.overflow = "unset";
    };
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  return (
    <div className="airm-modal-overlay" onClick={onClose}>
      <div className="airm-modal" onClick={(e) => e.stopPropagation()}>
        <div className="airm-modal-header">
          <h2 className="airm-modal-title">{title}</h2>
          <button className="airm-modal-close" onClick={onClose} aria-label="Fermer">
            &times;
          </button>
        </div>
        <div className="airm-modal-body">{children}</div>
      </div>
    </div>
  );
}
