"use client";

import { useState, useEffect } from "react";
import { authApi, QRCodeResponse, UserInfo } from "@/lib/api";

interface Props {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: (sessionId: string, user: UserInfo, platform: "bilibili" | "douyin") => void;
}

export default function LoginModal({ isOpen, onClose, onSuccess }: Props) {
  const [platform, setPlatform] = useState<"bilibili" | "douyin">("bilibili");
  const [qr, setQr] = useState<QRCodeResponse | null>(null);
  const [status, setStatus] = useState<"loading" | "ready" | "scanned" | "success" | "error">("loading");
  const [polling, setPolling] = useState(false);
  const [douyinCookie, setDouyinCookie] = useState("");
  const [douyinUname, setDouyinUname] = useState("");
  const [douyinLoading, setDouyinLoading] = useState(false);
  const [douyinError, setDouyinError] = useState<string | null>(null);

  const getQR = async () => {
    setStatus("loading");
    try {
      const data = await authApi.getQRCode();
      setQr(data);
      setStatus("ready");
      setPolling(true);
    } catch {
      setStatus("error");
    }
  };

  useEffect(() => {
    if (isOpen && platform === "bilibili") getQR();
    if (isOpen && platform !== "bilibili") {
      setPolling(false);
      setQr(null);
      setStatus("loading");
    }
    if (!isOpen) {
      setPolling(false);
      setQr(null);
    }
  }, [isOpen, platform]);

  useEffect(() => {
    if (!polling || !qr) return;
    const timer = setInterval(async () => {
      try {
        const res = await authApi.pollQRCode(qr.qrcode_key);
        if (res.status === "scanned") setStatus("scanned");
        else if (res.status === "confirmed") {
          setPolling(false);
          setStatus("success");
          setTimeout(() => onSuccess(res.session_id!, res.user_info!, "bilibili"), 500);
        } else if (res.status === "expired") {
          setPolling(false);
          setStatus("error");
        }
      } catch { }
    }, 2000);
    return () => clearInterval(timer);
  }, [polling, qr, onSuccess]);

  if (!isOpen) return null;

  const submitDouyinCookie = async () => {
    if (!douyinCookie.trim() || douyinLoading) return;
    setDouyinError(null);
    setDouyinLoading(true);
    try {
      const result = await authApi.loginDouyinByCookie(douyinCookie.trim(), douyinUname.trim() || undefined);
      onSuccess(result.session_id, result.user_info, result.platform);
    } catch (e) {
      setDouyinError(e instanceof Error ? e.message : "登录失败，请检查 Cookie");
    } finally {
      setDouyinLoading(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-card" onClick={(e) => e.stopPropagation()}>
        <h2 className="modal-title">登录</h2>
        <p className="modal-subtitle">选择平台并完成授权</p>

        <div className="mt-3 flex gap-2">
          <button
            className={`btn ${platform === "bilibili" ? "btn-primary" : "btn-ghost"}`}
            onClick={() => setPlatform("bilibili")}
          >
            B站扫码
          </button>
          <button
            className={`btn ${platform === "douyin" ? "btn-primary" : "btn-ghost"}`}
            onClick={() => setPlatform("douyin")}
          >
            抖音Cookie
          </button>
        </div>

        {platform === "bilibili" ? (
          <div className="mt-4 flex justify-center">
            {status === "loading" && (
              <div className="w-48 h-48 flex items-center justify-center border border-dashed border-[var(--border)] rounded-2xl">
                <div className="w-8 h-8 border-2 border-[var(--accent)] border-t-transparent rounded-full animate-spin" />
              </div>
            )}

            {(status === "ready" || status === "scanned") && qr && (
              <div className="relative">
                <img src={qr.qrcode_image_base64} alt="二维码" className="w-48 h-48 rounded-2xl border border-[var(--border)]" />
                {status === "scanned" && (
                  <div className="absolute inset-0 bg-white/90 rounded-2xl flex flex-col items-center justify-center">
                    <div className="status-pill">已扫码</div>
                    <span className="text-sm mt-3">请在手机上确认</span>
                  </div>
                )}
              </div>
            )}

            {status === "success" && (
              <div className="w-48 h-48 flex flex-col items-center justify-center">
                <div className="status-pill">登录成功</div>
                <p className="text-sm text-[var(--muted)] mt-3">正在进入工作台</p>
              </div>
            )}

            {status === "error" && (
              <div className="w-48 h-48 flex flex-col items-center justify-center">
                <p className="text-sm text-[var(--muted)] mb-3">二维码已过期</p>
                <button onClick={getQR} className="btn btn-primary">重新获取</button>
              </div>
            )}
          </div>
        ) : (
          <div className="mt-4 space-y-3">
            <input
              value={douyinUname}
              onChange={(e) => setDouyinUname(e.target.value)}
              placeholder="显示名称（可选）"
              className="input"
            />
            <textarea
              value={douyinCookie}
              onChange={(e) => setDouyinCookie(e.target.value)}
              placeholder="粘贴完整抖音 Cookie（浏览器开发者工具复制）"
              className="input"
              rows={4}
            />
            {douyinError && <p className="text-sm text-red-500">{douyinError}</p>}
            <button onClick={submitDouyinCookie} className="btn btn-primary w-full" disabled={douyinLoading || !douyinCookie.trim()}>
              {douyinLoading ? "登录中..." : "使用 Cookie 登录"}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
