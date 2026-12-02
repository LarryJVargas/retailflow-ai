import { useState, useEffect, useCallback, useRef } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { Sidebar, NavigationTab } from "./components/layout/Sidebar";
import { Header } from "./components/layout/Header";
import { KpiCards } from "./components/dashboard/KpiCards";
import { ProductTable } from "./components/products/ProductTable";
import { ProductModal } from "./components/products/ProductModal";
import { DeleteConfirmModal } from "./components/products/DeleteConfirmModal";
import { CriticalInventoryView } from "./components/inventory/CriticalInventoryView";
import { AiAnalysisPanel } from "./components/ai/AiAnalysisPanel";
import {
  Notification,
  NotificationState,
} from "./components/common/Notification";
import { api, getApiErrorMessage } from "./services/api";
import { Product, ProductCreate, ProductUpdate } from "./types/product";
import { InventorySummary, InventoryItem } from "./types/inventory";
import { InventoryAnalysisResponse } from "./types/ai";
import { DemoBanner } from "./components/common/DemoBanner";
import { DemoStatusResponse } from "./types/demo";

const TAB_ROUTES: Record<NavigationTab, string> = {
  dashboard: "/",
  products: "/products",
  critical: "/inventory/critical",
  ai: "/ai-analysis",
};

const ROUTE_TABS: Record<string, NavigationTab> = {
  "/": "dashboard",
  "/products": "products",
  "/inventory/critical": "critical",
  "/ai-analysis": "ai",
};

export default function App() {
  const location = useLocation();
  const navigate = useNavigate();

  const pathname = location.pathname.replace(/\/+$/, "") || "/";

  const currentTab: NavigationTab = ROUTE_TABS[pathname] ?? "dashboard";

  const setCurrentTab = (tab: NavigationTab) => {
    if (pathname !== TAB_ROUTES[tab]) {
      navigate(TAB_ROUTES[tab]);
    }
  };

  useEffect(() => {
    if (!Object.prototype.hasOwnProperty.call(ROUTE_TABS, pathname)) {
      navigate("/", { replace: true });
    }
  }, [pathname, navigate]);

  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState<boolean>(false);

  // Estados de datos
  const [products, setProducts] = useState<Product[]>([]);
  const [summary, setSummary] = useState<InventorySummary | null>(null);
  const [lowStockItems, setLowStockItems] = useState<InventoryItem[]>([]);
  const [outOfStockItems, setOutOfStockItems] = useState<InventoryItem[]>([]);
  const [aiAnalysis, setAiAnalysis] =
    useState<InventoryAnalysisResponse | null>(null);
  const [demoStatus, setDemoStatus] = useState<DemoStatusResponse | null>(null);

  const [demoStatusError, setDemoStatusError] = useState<boolean>(false);

  // Estados de UI y carga
  const [loading, setLoading] = useState<boolean>(true);
  const [isRefreshing, setIsRefreshing] = useState<boolean>(false);
  const [isDownloadingReport, setIsDownloadingReport] =
    useState<boolean>(false);
  const [isAiLoading, setIsAiLoading] = useState<boolean>(false);
  const [aiError, setAiError] = useState<string | null>(null);
  const aiRequestInProgress = useRef(false);
  const dataRequestId = useRef(0);
  const demoStatusRequestId = useRef(0);
  const inventoryRevision = useRef(0);

  const reportRequestInProgress = useRef(false);

  const notificationTimeout = useRef<ReturnType<typeof setTimeout> | null>(
    null,
  );

  // Modales
  const [isProductModalOpen, setIsProductModalOpen] = useState<boolean>(false);
  const [editingProduct, setEditingProduct] = useState<Product | null>(null);
  const [isSubmittingProduct, setIsSubmittingProduct] =
    useState<boolean>(false);
  const [productModalError, setProductModalError] = useState<string | null>(
    null,
  );

  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState<boolean>(false);
  const [deletingProduct, setDeletingProduct] = useState<Product | null>(null);
  const [isDeleting, setIsDeleting] = useState<boolean>(false);

  // Notificaciones
  const [notification, setNotification] = useState<NotificationState | null>(
    null,
  );

  const showNotification = useCallback(
    (type: "success" | "error" | "info", message: string) => {
      if (notificationTimeout.current !== null) {
        clearTimeout(notificationTimeout.current);
      }

      setNotification({ type, message });

      notificationTimeout.current = setTimeout(() => {
        setNotification(null);
        notificationTimeout.current = null;
      }, 5000);
    },
    [],
  );

  useEffect(() => {
    return () => {
      if (notificationTimeout.current !== null) {
        clearTimeout(notificationTimeout.current);
      }
    };
  }, []);

  const protectedSkus = demoStatus?.demo_mode
    ? (demoStatus.catalog?.protected_skus ?? [])
    : [];

  const catalogFull = Boolean(
    demoStatus?.demo_mode &&
    demoStatus.catalog &&
    demoStatus.catalog.current_products >= demoStatus.catalog.max_products,
  );

  const loadDemoStatus = useCallback(async () => {
    const requestId = ++demoStatusRequestId.current;

    try {
      const status = await api.getDemoStatus();

      if (requestId !== demoStatusRequestId.current) {
        return;
      }

      setDemoStatus(status);
      setDemoStatusError(false);
    } catch (err) {
      if (requestId !== demoStatusRequestId.current) {
        return;
      }

      console.warn("No se pudo consultar el estado del modo demo.", err);

      setDemoStatusError(true);
    }
  }, []);

  // Carga inicial y refresco de datos

  // Carga inicial y refresco de datos
  const loadData = useCallback(
    async (quiet = false) => {
      const requestId = ++dataRequestId.current;

      if (!quiet) {
        setLoading(true);
      } else {
        setIsRefreshing(true);
      }

      const demoStatusRequest = loadDemoStatus();

      try {
        const [prodsData, summaryData, lowData, outData] = await Promise.all([
          api.getProducts(0, 500),
          api.getInventorySummary(),
          api.getLowStockProducts(),
          api.getOutOfStockProducts(),
        ]);

        if (requestId !== dataRequestId.current) {
          return;
        }

        setProducts(prodsData);
        setSummary(summaryData);
        setLowStockItems(lowData);
        setOutOfStockItems(outData);
      } catch (err) {
        if (requestId !== dataRequestId.current) {
          return;
        }

        showNotification(
          "error",
          getApiErrorMessage(
            err,
            "Error al conectar con el backend de RetailFlow AI.",
          ),
        );
      } finally {
        await demoStatusRequest;

        if (requestId === dataRequestId.current) {
          setLoading(false);
          setIsRefreshing(false);
        }
      }
    },
    [loadDemoStatus, showNotification],
  );

  useEffect(() => {
    loadData();
  }, [loadData]);

  const invalidateAiAnalysis = () => {
    inventoryRevision.current += 1;

    setAiAnalysis(null);
    setAiError(null);
  };

  // Manejo de productos (Crear / Editar)
  const handleOpenCreateModal = () => {
    if (catalogFull) {
      showNotification("error", "El catálogo alcanzó su capacidad máxima.");
      return;
    }
    setEditingProduct(null);
    setProductModalError(null);
    setIsProductModalOpen(true);
  };

  const handleOpenEditModal = (product: Product) => {
    if (protectedSkus.includes(product.sku)) {
      showNotification(
        "error",
        "Los productos originales están protegidos en modo demo.",
      );
      return;
    }
    setEditingProduct(product);
    setProductModalError(null);
    setIsProductModalOpen(true);
  };

  const handleSaveProduct = async (data: ProductCreate | ProductUpdate) => {
    setIsSubmittingProduct(true);
    setProductModalError(null);
    try {
      if (editingProduct) {
        await api.updateProduct(editingProduct.id, data as ProductUpdate);
        showNotification(
          "success",
          `Producto '${editingProduct.sku}' actualizado correctamente.`,
        );
      } else {
        const created = await api.createProduct(data as ProductCreate);
        showNotification(
          "success",
          `Producto '${created.sku}' creado con éxito.`,
        );
      }
      invalidateAiAnalysis();

      setIsProductModalOpen(false);

      await loadData(true);
    } catch (err) {
      setProductModalError(
        getApiErrorMessage(err, "No se pudo guardar el producto."),
      );

      await loadDemoStatus();
    } finally {
      setIsSubmittingProduct(false);
    }
  };

  // Manejo de eliminación
  const handleOpenDeleteModal = (product: Product) => {
    if (protectedSkus.includes(product.sku)) {
      showNotification(
        "error",
        "Los productos originales están protegidos en modo demo.",
      );
      return;
    }
    setDeletingProduct(product);
    setIsDeleteModalOpen(true);
  };

  const handleConfirmDelete = async () => {
    if (!deletingProduct) return;
    setIsDeleting(true);
    try {
      await api.deleteProduct(deletingProduct.id);
      showNotification(
        "success",
        `Producto '${deletingProduct.sku}' eliminado.`,
      );
      invalidateAiAnalysis();

      setIsDeleteModalOpen(false);

      await loadData(true);
    } catch (err) {
      const msg = getApiErrorMessage(err, "No se pudo eliminar el producto.");

      showNotification("error", msg);

      await loadDemoStatus();
    } finally {
      setIsDeleting(false);
    }
  };

  // Descarga de reporte CSV
  const handleDownloadReport = async () => {
    if (reportRequestInProgress.current) return;

    reportRequestInProgress.current = true;
    setIsDownloadingReport(true);
    try {
      const { blob, filename } = await api.downloadInventoryReport();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
      showNotification(
        "success",
        `Reporte '${filename}' descargado correctamente.`,
      );
    } catch (err) {
      const msg = getApiErrorMessage(err, "Fallo en la descarga del CSV.");

      showNotification("error", msg);
    } finally {
      reportRequestInProgress.current = false;

      setIsDownloadingReport(false);
    }
  };

  // Ejecución de análisis de IA

  const handleRunAiAnalysis = async () => {
    if (aiRequestInProgress.current) return;

    aiRequestInProgress.current = true;

    const analysisRevision = inventoryRevision.current;

    setIsAiLoading(true);
    setAiError(null);

    try {
      const result = await api.analyzeInventory();

      if (analysisRevision !== inventoryRevision.current) {
        showNotification(
          "info",
          "El inventario se actualizó durante el análisis. Ejecutá un nuevo análisis.",
        );

        return;
      }

      setAiAnalysis(result);

      if (result.source === "gemini") {
        showNotification(
          "success",
          "Análisis completado exitosamente mediante Gemini AI.",
        );
      } else {
        showNotification(
          "info",
          "Análisis completado mediante el motor determinista de RetailFlow AI.",
        );
      }
    } catch (err) {
      if (analysisRevision !== inventoryRevision.current) {
        return;
      }

      const msg = getApiErrorMessage(
        err,
        "No se pudo obtener el análisis de inventario.",
      );

      setAiError(msg);
      showNotification("error", msg);
    } finally {
      try {
        await loadDemoStatus();
      } finally {
        aiRequestInProgress.current = false;
        setIsAiLoading(false);
      }
    }
  };

  const criticalCount = lowStockItems.length + outOfStockItems.length;

  const getPageTitle = () => {
    switch (currentTab) {
      case "dashboard":
        return {
          title: "Panel General de Inventario",
          subtitle:
            "Métricas de disponibilidad en tiempo real y estado de catálogo",
        };
      case "products":
        return {
          title: "Catálogo de Productos",
          subtitle:
            "Administración, altas, modificaciones y control de existencias",
        };
      case "critical":
        return {
          title: "Inventario Crítico",
          subtitle:
            "Artículos con necesidad inmediata de reposición en góndola",
        };
      case "ai":
        return {
          title: "Análisis Inteligente de Inventario",
          subtitle:
            "Diagnóstico contextual y priorización de reaprovisionamiento",
        };
    }
  };

  const { title, subtitle } = getPageTitle();

  const handleRefresh = async () => {
    invalidateAiAnalysis();

    await loadData(true);
  };

  return (
    <div className="flex h-screen supports-[height:100dvh]:h-dvh bg-slate-50 overflow-hidden">
      {/* Sidebar fijo en escritorio y drawer en móvil */}
      <Sidebar
        currentTab={currentTab}
        onSelectTab={setCurrentTab}
        criticalCount={criticalCount}
        isOpen={isMobileMenuOpen}
        onClose={() => setIsMobileMenuOpen(false)}
      />

      {/* Área principal */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Header superior */}
        <Header
          title={title}
          subtitle={subtitle}
          onDownloadReport={handleDownloadReport}
          onOpenCreateModal={handleOpenCreateModal}
          onRefresh={handleRefresh}
          onOpenMobileMenu={() => setIsMobileMenuOpen(true)}
          isMobileMenuOpen={isMobileMenuOpen}
          isDownloadingReport={isDownloadingReport}
          isRefreshing={isRefreshing}
          catalogFull={catalogFull}
        />

        {/* Notificación flotante / Toast */}
        <div className="fixed bottom-4 left-4 right-4 sm:left-auto sm:bottom-5 sm:right-5 sm:max-w-md z-50 pointer-events-none">
          <div className="pointer-events-auto">
            <Notification
              notification={notification}
              onClose={() => setNotification(null)}
            />
          </div>
        </div>

        {/* Contenido scrolleable */}
        <main className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-6">
          {demoStatusError && (
            <div
              role="status"
              className="rounded-lg border border-amber-200 bg-amber-50 p-3 text-xs text-amber-800"
            >
              No se pudo actualizar el estado del modo demo. La información
              sobre los límites puede no estar disponible o estar
              desactualizada.
            </div>
          )}
          {demoStatus?.demo_mode && <DemoBanner status={demoStatus} />}
          {currentTab === "dashboard" && (
            <div className="space-y-6">
              <KpiCards summary={summary} loading={loading} />

              <div className="space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h2 className="text-sm font-bold uppercase tracking-wider text-slate-700">
                    Artículos en Catálogo
                  </h2>
                  <button
                    onClick={() => setCurrentTab("products")}
                    className="text-xs font-semibold text-retail-700 hover:text-retail-800"
                  >
                    Ver catálogo completo &rarr;
                  </button>
                </div>
                <ProductTable
                  products={products}
                  loading={loading}
                  onEdit={handleOpenEditModal}
                  onDelete={handleOpenDeleteModal}
                  protectedSkus={protectedSkus}
                />
              </div>
            </div>
          )}

          {currentTab === "products" && (
            <div className="space-y-4">
              <ProductTable
                products={products}
                loading={loading}
                onEdit={handleOpenEditModal}
                onDelete={handleOpenDeleteModal}
                protectedSkus={protectedSkus}
              />
            </div>
          )}

          {currentTab === "critical" && (
            <CriticalInventoryView
              lowStockItems={lowStockItems}
              outOfStockItems={outOfStockItems}
              loading={loading}
              onNavigateToAi={() => setCurrentTab("ai")}
            />
          )}

          {currentTab === "ai" && (
            <AiAnalysisPanel
              analysis={aiAnalysis}
              loading={isAiLoading}
              onRunAnalysis={handleRunAiAnalysis}
              error={aiError}
              demoStatus={demoStatus}
              demoStatusError={demoStatusError}
            />
          )}
        </main>
      </div>

      {/* Modal de Crear / Editar Producto */}
      <ProductModal
        isOpen={isProductModalOpen}
        onClose={() => setIsProductModalOpen(false)}
        onSubmit={handleSaveProduct}
        product={editingProduct}
        loading={isSubmittingProduct}
        error={productModalError}
        protectedSkus={protectedSkus}
      />

      {/* Modal de Confirmar Eliminación */}
      <DeleteConfirmModal
        isOpen={isDeleteModalOpen}
        onClose={() => setIsDeleteModalOpen(false)}
        onConfirm={handleConfirmDelete}
        product={deletingProduct}
        loading={isDeleting}
      />
    </div>
  );
}
