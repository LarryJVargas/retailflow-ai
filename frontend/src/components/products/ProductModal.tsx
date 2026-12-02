import React, { useState, useEffect, useRef, useId } from "react";
import { Modal } from "../common/Modal";
import { Button } from "../common/Button";
import { Product, ProductCreate, ProductUpdate } from "../../types/product";

const MAX_PRICE = 999_999_999.99;
const MAX_STOCK = 1_000_000;

const MAX_NAME_LENGTH = 100;
const MAX_SKU_LENGTH = 50;
const MAX_CATEGORY_LENGTH = 50;

interface ProductModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (data: ProductCreate | ProductUpdate) => Promise<void>;
  product?: Product | null;
  loading: boolean;
  error?: string | null;
  protectedSkus?: string[];
}

export const ProductModal: React.FC<ProductModalProps> = ({
  isOpen,
  onClose,
  onSubmit,
  product,
  loading,
  error,
  protectedSkus = [],
}) => {
  const isEditing = Boolean(product);
  const submitInFlight = useRef(false);
  const formId = useId();

  const [formData, setFormData] = useState({
    name: "",
    sku: "",
    category: "",
    price: "",
    stock: "",
    minimum_stock: "",
  });

  const [localErrors, setLocalErrors] = useState<Record<string, string>>({});

  useEffect(() => {
    if (product) {
      setFormData({
        name: product.name,
        sku: product.sku,
        category: product.category,
        price: product.price.toString(),
        stock: product.stock.toString(),
        minimum_stock: product.minimum_stock.toString(),
      });
    } else {
      setFormData({
        name: "",
        sku: "",
        category: "",
        price: "",
        stock: "0",
        minimum_stock: "5",
      });
    }
    setLocalErrors({});
  }, [product, isOpen]);

  const validate = (): boolean => {
    const errs: Record<string, string> = {};

    const normalizedName = formData.name.trim();
    const normalizedSku = formData.sku.trim().toUpperCase();
    const normalizedCategory = formData.category.trim();

    if (!normalizedName) {
      errs.name = "El nombre es obligatorio.";
    } else if (normalizedName.length > MAX_NAME_LENGTH) {
      errs.name = "El nombre no puede superar los 100 caracteres.";
    }

    if (!normalizedSku) {
      errs.sku = "El código SKU es obligatorio.";
    } else if (normalizedSku.length > MAX_SKU_LENGTH) {
      errs.sku = "El SKU no puede superar los 50 caracteres.";
    } else if (protectedSkus.includes(normalizedSku)) {
      errs.sku = "Este código SKU está reservado para un producto original.";
    }

    if (!normalizedCategory) {
      errs.category = "La categoría es obligatoria.";
    } else if (normalizedCategory.length > MAX_CATEGORY_LENGTH) {
      errs.category = "La categoría no puede superar los 50 caracteres.";
    }

    const priceNum = Number(formData.price);

    if (
      !formData.price.trim() ||
      !Number.isFinite(priceNum) ||
      priceNum < 0 ||
      priceNum > MAX_PRICE
    ) {
      errs.price = "El precio debe estar entre 0 y 999.999.999,99.";
    }

    const stockNum = Number(formData.stock);

    if (
      !formData.stock.trim() ||
      !Number.isInteger(stockNum) ||
      stockNum < 0 ||
      stockNum > MAX_STOCK
    ) {
      errs.stock = "El stock debe ser un entero entre 0 y 1.000.000.";
    }

    const minStockNum = Number(formData.minimum_stock);

    if (
      !formData.minimum_stock.trim() ||
      !Number.isInteger(minStockNum) ||
      minStockNum < 0 ||
      minStockNum > MAX_STOCK
    ) {
      errs.minimum_stock =
        "El stock mínimo debe ser un entero entre 0 y 1.000.000.";
    }

    setLocalErrors(errs);

    return Object.keys(errs).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (loading || submitInFlight.current) return;

    if (!validate()) return;

    const payload = {
      name: formData.name.trim(),
      sku: formData.sku.trim().toUpperCase(),
      category: formData.category.trim(),
      price: Number(formData.price),
      stock: Number(formData.stock),
      minimum_stock: Number(formData.minimum_stock),
    };

    submitInFlight.current = true;

    try {
      await onSubmit(payload);
    } finally {
      submitInFlight.current = false;
    }
  };

  return (
    <Modal
      closeDisabled={loading}
      isOpen={isOpen}
      onClose={() => {
        if (!loading && !submitInFlight.current) {
          onClose();
        }
      }}
      title={
        isEditing
          ? `Editar Producto: ${product?.sku}`
          : "Registrar Nuevo Producto"
      }
      maxWidth="md"
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && (
          <div className="p-3 text-xs rounded-lg bg-rose-50 border border-rose-200 text-rose-700 font-medium">
            {error}
          </div>
        )}

        <div>
          <label
            htmlFor={`${formId}-name`}
            className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1"
          >
            Nombre del Producto *
          </label>
          <input
            id={`${formId}-name`}
            name="name"
            disabled={loading}
            type="text"
            required
            value={formData.name}
            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
            placeholder="ej. Arroz Largo Fino 1kg"
            className="w-full px-3 py-2 text-sm border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-retail-600 focus:border-transparent"
          />
          {localErrors.name && (
            <p className="text-xs text-rose-600 mt-1">{localErrors.name}</p>
          )}
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label
              htmlFor={`${formId}-sku`}
              className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1"
            >
              Código SKU *
            </label>
            <input
              id={`${formId}-sku`}
              name="sku"
              disabled={loading}
              type="text"
              required
              value={formData.sku}
              onChange={(e) =>
                setFormData({ ...formData, sku: e.target.value })
              }
              placeholder="ej. ARR-LAR-001"
              className="w-full px-3 py-2 text-sm font-mono border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-retail-600 focus:border-transparent uppercase"
            />
            {localErrors.sku && (
              <p className="text-xs text-rose-600 mt-1">{localErrors.sku}</p>
            )}
          </div>

          <div>
            <label
              htmlFor={`${formId}-category`}
              className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1"
            >
              Categoría *
            </label>
            <input
              id={`${formId}-category`}
              name="category"
              disabled={loading}
              type="text"
              required
              value={formData.category}
              onChange={(e) =>
                setFormData({ ...formData, category: e.target.value })
              }
              placeholder="ej. Almacén"
              className="w-full px-3 py-2 text-sm border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-retail-600 focus:border-transparent"
            />
            {localErrors.category && (
              <p className="text-xs text-rose-600 mt-1">
                {localErrors.category}
              </p>
            )}
          </div>
        </div>

        <div>
          <label
            htmlFor={`${formId}-price`}
            className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1"
          >
            Precio Unitario ($) *
          </label>
          <input
            id={`${formId}-price`}
            name="price"
            disabled={loading}
            type="number"
            step="0.01"
            min="0"
            required
            value={formData.price}
            onChange={(e) =>
              setFormData({ ...formData, price: e.target.value })
            }
            placeholder="0.00"
            className="w-full px-3 py-2 text-sm border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-retail-600 focus:border-transparent"
          />
          {localErrors.price && (
            <p className="text-xs text-rose-600 mt-1">{localErrors.price}</p>
          )}
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label
              htmlFor={`${formId}-stock`}
              className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1"
            >
              Stock Actual *
            </label>
            <input
              id={`${formId}-stock`}
              name="stock"
              disabled={loading}
              type="number"
              min="0"
              required
              value={formData.stock}
              onChange={(e) =>
                setFormData({ ...formData, stock: e.target.value })
              }
              className="w-full px-3 py-2 text-sm border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-retail-600 focus:border-transparent"
            />
            {localErrors.stock && (
              <p className="text-xs text-rose-600 mt-1">{localErrors.stock}</p>
            )}
          </div>

          <div>
            <label
              htmlFor={`${formId}-minimum-stock`}
              className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1"
            >
              Stock Mínimo (Alerta) *
            </label>
            <input
              id={`${formId}-minimum-stock`}
              name="minimum_stock"
              disabled={loading}
              type="number"
              min="0"
              required
              value={formData.minimum_stock}
              onChange={(e) =>
                setFormData({ ...formData, minimum_stock: e.target.value })
              }
              className="w-full px-3 py-2 text-sm border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-retail-600 focus:border-transparent"
            />
            {localErrors.minimum_stock && (
              <p className="text-xs text-rose-600 mt-1">
                {localErrors.minimum_stock}
              </p>
            )}
          </div>
        </div>

        <div className="pt-4 border-t border-slate-100 flex flex-col-reverse sm:flex-row sm:items-center sm:justify-end gap-2.5">
          <Button
            type="button"
            variant="outline"
            onClick={onClose}
            disabled={loading}
            className="w-full sm:w-auto"
          >
            Cancelar
          </Button>
          <Button
            type="submit"
            variant="primary"
            loading={loading}
            className="w-full sm:w-auto"
          >
            {isEditing ? "Guardar Cambios" : "Registrar Producto"}
          </Button>
        </div>
      </form>
    </Modal>
  );
};
