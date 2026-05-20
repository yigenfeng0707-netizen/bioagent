"""
Payment Integration Module - Alipay & WeChat Pay
Supports QR code payment for commercial use
"""

import json
import time
import uuid
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, Optional, Any, Callable
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


class PaymentProvider(Enum):
    """Supported payment providers"""
    ALIPAY = "alipay"
    WECHAT = "wechat"


class PaymentStatus(Enum):
    """Payment status"""
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    EXPIRED = "expired"
    REFUNDED = "refunded"


@dataclass
class PaymentOrder:
    """Payment order data"""
    order_id: str
    user_id: str
    amount: float  # Amount in CNY
    subject: str
    provider: PaymentProvider
    status: PaymentStatus = PaymentStatus.PENDING
    qr_code_url: Optional[str] = None
    trade_no: Optional[str] = None  # Provider's trade number
    created_at: datetime = field(default_factory=datetime.now)
    paid_at: Optional[datetime] = None
    expired_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class PaymentManager:
    """
    Payment manager supporting Alipay and WeChat Pay
    Uses QR code payment (face-to-face payment) for easy integration
    """
    
    def __init__(
        self,
        alipay_config: Optional[Dict[str, str]] = None,
        wechat_config: Optional[Dict[str, str]] = None,
        callback_url: Optional[str] = None
    ):
        self.alipay_config = alipay_config or {}
        self.wechat_config = wechat_config or {}
        self.callback_url = callback_url or "https://your-domain.com/api/v1/payments/callback"
        
        # Initialize payment clients
        self._alipay_client = None
        self._wechat_client = None
        
        # Order storage (use database in production)
        self._orders: Dict[str, PaymentOrder] = {}
        
        # Callback handlers
        self._payment_success_handlers: List[Callable[[PaymentOrder], None]] = []
        
        self._init_clients()
    
    def _init_clients(self):
        """Initialize payment clients"""
        # Initialize Alipay client
        if self.alipay_config.get('app_id'):
            try:
                from alipay import AliPay
                self._alipay_client = AliPay(
                    appid=self.alipay_config['app_id'],
                    app_notify_url=self.callback_url,
                    app_private_key_string=self.alipay_config.get('private_key', ''),
                    alipay_public_key_string=self.alipay_config.get('alipay_public_key', ''),
                    sign_type="RSA2",
                    debug=self.alipay_config.get('sandbox', False)
                )
                logger.info("Alipay client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Alipay client: {e}")
        
        # Initialize WeChat Pay client
        if self.wechat_config.get('mch_id'):
            try:
                # WeChat Pay uses different approach - will implement via requests
                self._wechat_client = WeChatPayClient(
                    mch_id=self.wechat_config['mch_id'],
                    mch_key=self.wechat_config.get('mch_key', ''),
                    app_id=self.wechat_config.get('app_id', ''),
                    notify_url=self.callback_url
                )
                logger.info("WeChat Pay client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize WeChat Pay client: {e}")
    
    def create_order(
        self,
        user_id: str,
        amount: float,
        subject: str,
        provider: PaymentProvider,
        expire_minutes: int = 30,
        metadata: Optional[Dict[str, Any]] = None
    ) -> PaymentOrder:
        """
        Create a payment order and generate QR code
        
        Args:
            user_id: User ID
            amount: Payment amount in CNY
            subject: Payment subject/description
            provider: Payment provider (alipay/wechat)
            expire_minutes: Order expiration time in minutes
            metadata: Additional metadata
            
        Returns:
            PaymentOrder with QR code URL
        """
        order_id = f"BIO{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:8].upper()}"
        
        order = PaymentOrder(
            order_id=order_id,
            user_id=user_id,
            amount=amount,
            subject=subject,
            provider=provider,
            expired_at=datetime.now() + timedelta(minutes=expire_minutes),
            metadata=metadata or {}
        )
        
        # Generate QR code based on provider
        if provider == PaymentProvider.ALIPAY and self._alipay_client:
            qr_url = self._create_alipay_qr(order)
        elif provider == PaymentProvider.WECHAT and self._wechat_client:
            qr_url = self._create_wechat_qr(order)
        else:
            # Demo mode - generate a mock QR code URL
            qr_url = self._create_demo_qr(order)
        
        order.qr_code_url = qr_url
        self._orders[order_id] = order
        
        logger.info(f"Created payment order: {order_id} for user: {user_id}, amount: {amount}")
        return order
    
    def _create_alipay_qr(self, order: PaymentOrder) -> str:
        """Create Alipay QR code"""
        try:
            # Use Alipay face-to-face payment (当面付)
            result = self._alipay_client.api_alipay_trade_precreate(
                subject=order.subject,
                out_trade_no=order.order_id,
                total_amount=str(order.amount),
                timeout_express="30m"  # 30 minutes
            )
            
            if result.get("code") == "10000":
                qr_code = result.get("qr_code")
                order.trade_no = result.get("trade_no")
                logger.info(f"Alipay QR created for order: {order.order_id}")
                return qr_code
            else:
                logger.error(f"Alipay QR creation failed: {result}")
                return self._create_demo_qr(order)
                
        except Exception as e:
            logger.error(f"Failed to create Alipay QR: {e}")
            return self._create_demo_qr(order)
    
    def _create_wechat_qr(self, order: PaymentOrder) -> str:
        """Create WeChat Pay QR code"""
        try:
            result = self._wechat_client.create_native_order(
                body=order.subject,
                out_trade_no=order.order_id,
                total_fee=int(order.amount * 100),  # WeChat uses cents
                product_id=order.metadata.get('product_id', 'BIO_RESEARCH')
            )
            
            if result.get("return_code") == "SUCCESS" and result.get("result_code") == "SUCCESS":
                qr_code = result.get("code_url")
                order.trade_no = result.get("transaction_id")
                logger.info(f"WeChat Pay QR created for order: {order.order_id}")
                return qr_code
            else:
                logger.error(f"WeChat Pay QR creation failed: {result}")
                return self._create_demo_qr(order)
                
        except Exception as e:
            logger.error(f"Failed to create WeChat Pay QR: {e}")
            return self._create_demo_qr(order)
    
    def _create_demo_qr(self, order: PaymentOrder) -> str:
        """Create demo QR code (for testing without real credentials)"""
        # In production, this would generate a real QR code image
        # For demo, we return a placeholder URL
        demo_url = f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=BIOAGENT_DEMO_{order.order_id}"
        logger.warning(f"Using demo QR for order: {order.order_id}")
        return demo_url
    
    def query_order(self, order_id: str) -> Optional[PaymentOrder]:
        """Query payment order status"""
        order = self._orders.get(order_id)
        if not order:
            return None
        
        # Check if expired
        if order.status == PaymentStatus.PENDING and order.expired_at:
            if datetime.now() > order.expired_at:
                order.status = PaymentStatus.EXPIRED
                logger.info(f"Order expired: {order_id}")
        
        # Query from provider if still pending
        if order.status == PaymentStatus.PENDING:
            self._query_provider_status(order)
        
        return order
    
    def _query_provider_status(self, order: PaymentOrder):
        """Query payment status from provider"""
        try:
            if order.provider == PaymentProvider.ALIPAY and self._alipay_client:
                result = self._alipay_client.api_alipay_trade_query(
                    out_trade_no=order.order_id
                )
                
                if result.get("trade_status") == "TRADE_SUCCESS":
                    order.status = PaymentStatus.PAID
                    order.paid_at = datetime.now()
                    self._on_payment_success(order)
                    
            elif order.provider == PaymentProvider.WECHAT and self._wechat_client:
                result = self._wechat_client.order_query(
                    out_trade_no=order.order_id
                )
                
                if result.get("trade_state") == "SUCCESS":
                    order.status = PaymentStatus.PAID
                    order.paid_at = datetime.now()
                    self._on_payment_success(order)
                    
        except Exception as e:
            logger.error(f"Failed to query provider status: {e}")
    
    def handle_callback(self, provider: PaymentProvider, data: Dict[str, Any]) -> bool:
        """
        Handle payment callback from provider
        
        Args:
            provider: Payment provider
            data: Callback data
            
        Returns:
            True if handled successfully
        """
        try:
            if provider == PaymentProvider.ALIPAY:
                return self._handle_alipay_callback(data)
            elif provider == PaymentProvider.WECHAT:
                return self._handle_wechat_callback(data)
            return False
        except Exception as e:
            logger.error(f"Failed to handle callback: {e}")
            return False
    
    def _handle_alipay_callback(self, data: Dict[str, Any]) -> bool:
        """Handle Alipay callback"""
        # Verify signature
        if not self._alipay_client.verify(data, data.get("sign")):
            logger.warning("Alipay callback signature verification failed")
            return False
        
        order_id = data.get("out_trade_no")
        trade_status = data.get("trade_status")
        
        if order_id in self._orders:
            order = self._orders[order_id]
            if trade_status in ["TRADE_SUCCESS", "TRADE_FINISHED"]:
                order.status = PaymentStatus.PAID
                order.paid_at = datetime.now()
                order.trade_no = data.get("trade_no")
                self._on_payment_success(order)
                logger.info(f"Alipay payment confirmed for order: {order_id}")
            return True
        return False
    
    def _handle_wechat_callback(self, data: Dict[str, Any]) -> bool:
        """Handle WeChat Pay callback"""
        # Verify signature
        if not self._wechat_client.verify_sign(data):
            logger.warning("WeChat Pay callback signature verification failed")
            return False
        
        order_id = data.get("out_trade_no")
        result_code = data.get("result_code")
        
        if order_id in self._orders and result_code == "SUCCESS":
            order = self._orders[order_id]
            order.status = PaymentStatus.PAID
            order.paid_at = datetime.now()
            order.trade_no = data.get("transaction_id")
            self._on_payment_success(order)
            logger.info(f"WeChat Pay payment confirmed for order: {order_id}")
            return True
        return False
    
    def _on_payment_success(self, order: PaymentOrder):
        """Handle successful payment"""
        for handler in self._payment_success_handlers:
            try:
                handler(order)
            except Exception as e:
                logger.error(f"Payment success handler failed: {e}")
    
    def on_payment_success(self, handler: Callable[[PaymentOrder], None]):
        """Register payment success handler"""
        self._payment_success_handlers.append(handler)
    
    def get_user_orders(
        self,
        user_id: str,
        status: Optional[PaymentStatus] = None
    ) -> list:
        """Get all orders for a user"""
        orders = [
            order for order in self._orders.values()
            if order.user_id == user_id
        ]
        if status:
            orders = [o for o in orders if o.status == status]
        return sorted(orders, key=lambda x: x.created_at, reverse=True)


class WeChatPayClient:
    """
    WeChat Pay API Client
    Implements native payment (扫码支付)
    """
    
    def __init__(self, mch_id: str, mch_key: str, app_id: str, notify_url: str):
        self.mch_id = mch_id
        self.mch_key = mch_key
        self.app_id = app_id
        self.notify_url = notify_url
        self.api_url = "https://api.mch.weixin.qq.com"
    
    def create_native_order(
        self,
        body: str,
        out_trade_no: str,
        total_fee: int,
        product_id: str
    ) -> Dict[str, Any]:
        """Create native payment order"""
        import requests
        import xml.etree.ElementTree as ET
        
        params = {
            "appid": self.app_id,
            "mch_id": self.mch_id,
            "nonce_str": self._generate_nonce(),
            "body": body,
            "out_trade_no": out_trade_no,
            "total_fee": total_fee,
            "spbill_create_ip": "127.0.0.1",
            "notify_url": self.notify_url,
            "trade_type": "NATIVE",
            "product_id": product_id
        }
        
        params["sign"] = self._generate_sign(params)
        
        xml_data = self._dict_to_xml(params)
        
        response = requests.post(
            f"{self.api_url}/pay/unifiedorder",
            data=xml_data.encode('utf-8'),
            headers={'Content-Type': 'application/xml'}
        )
        
        return self._xml_to_dict(response.content)
    
    def order_query(self, out_trade_no: str) -> Dict[str, Any]:
        """Query order status"""
        import requests
        
        params = {
            "appid": self.app_id,
            "mch_id": self.mch_id,
            "out_trade_no": out_trade_no,
            "nonce_str": self._generate_nonce()
        }
        
        params["sign"] = self._generate_sign(params)
        xml_data = self._dict_to_xml(params)
        
        response = requests.post(
            f"{self.api_url}/pay/orderquery",
            data=xml_data.encode('utf-8'),
            headers={'Content-Type': 'application/xml'}
        )
        
        return self._xml_to_dict(response.content)
    
    def verify_sign(self, data: Dict[str, Any]) -> bool:
        """Verify WeChat Pay signature"""
        sign = data.pop("sign", None)
        calculated_sign = self._generate_sign(data)
        return sign == calculated_sign
    
    def _generate_sign(self, params: Dict[str, Any]) -> str:
        """Generate WeChat Pay signature"""
        import hashlib
        
        # Filter out sign and empty values
        filtered = {k: v for k, v in params.items() if v and k != "sign"}
        
        # Sort by key
        sorted_params = sorted(filtered.items())
        
        # Create string
        string_a = "&".join([f"{k}={v}" for k, v in sorted_params])
        string_sign_temp = f"{string_a}&key={self.mch_key}"
        
        # MD5 hash
        return hashlib.md5(string_sign_temp.encode('utf-8')).hexdigest().upper()
    
    def _generate_nonce(self) -> str:
        """Generate random nonce string"""
        import random
        import string
        return ''.join(random.choices(string.ascii_letters + string.digits, k=32))
    
    def _dict_to_xml(self, data: Dict[str, Any]) -> str:
        """Convert dict to XML"""
        xml = "<xml>"
        for key, value in data.items():
            xml += f"<{key}><![CDATA[{value}]]></{key}>"
        xml += "</xml>"
        return xml
    
    def _xml_to_dict(self, xml_data: bytes) -> Dict[str, Any]:
        """Convert XML to dict"""
        import xml.etree.ElementTree as ET
        
        root = ET.fromstring(xml_data)
        result = {}
        for child in root:
            result[child.tag] = child.text
        return result
