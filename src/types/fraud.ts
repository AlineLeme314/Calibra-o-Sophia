export interface Account {
  id: string;
  name?: string;
  isHighRiskJurisdiction?: boolean;
}

export interface Transaction {
  id: string;
  amount: number;
  currency: string;
  senderId: string;
  receiverId: string;
  timestamp: Date;
  type: 'PIX' | 'TRANSFER' | 'ACCOUNT_OPENING' | 'CASH_DEPOSIT' | 'CASH_WITHDRAWAL';
  metadata?: {
    pixKey?: string;
    isFirstTransactionWithRecipient?: boolean;
    location?: string;
    [key: string]: any;
  };
}

export interface RuleResult {
  ruleName: string;
  triggered: boolean;
  score: number;
  details: string;
}

export type RiskLevel = 'low' | 'medium' | 'high' | 'critical';

export interface AnalysisResponse {
  riskScore: number;
  riskLevel: RiskLevel;
  triggeredRules: RuleResult[];
  recommendations: string[];
}

export interface Graph {
  nodes: Map<string, Account>;
  edges: {
    from: string;
    to: string;
    amount: number;
    timestamp: Date;
    transactionId: string;
  }[];
}

export interface Cycle {
  path: string[];
  totalAmount: number;
}
